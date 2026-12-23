"""One randomized VJP of the frozen BF16 Qwen teacher, evaluated in FP32.

Only cal7[:2] is used. L_t is the true next-token negative log probability,
s_t are independent Rademacher variables. Each saved G_i is the derivative
of sum_t s_t L_t w.r.t. the outputs of a projection, BEFORE rotary position
embedding / nonlinearities. It includes all subsequent attention paths.
'residual' denotes the gradient at the OUTPUT of the whole block.

For a deterministic perturbation E_i independent of s, put
    u_i = sum(G_i * E_i)                   (contract positions AND channels).
Then E_s[u_i u_j]/n = (1/n) sum_t <dL_t/dY_i,E_i><dL_t/dY_j,E_j>.
In particular G_i**2/n estimates the diagonal of the empirical Fisher on
projection outputs. This is a one-probe estimator, not a population Fisher.
Squaring per row before summing drops cross-position terms for shared weights.
Reusing s to select E_i voids the unbiasedness guarantee for that selection.
No gradient steps are applied to the model.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import resource
import time
import numpy as np
from scipy.special import expit
from model import norm

SEED = 20261222
CONTEXTS = 2


def rms_vjp(x, scale, eps, grad):
    """Jacobian transpose times grad for x*scale/sqrt(mean(x*x)+eps)."""
    inv = 1 / np.sqrt((x * x).mean(axis=-1, keepdims=True) + eps)
    u = x * inv
    g = grad * scale
    return inv * (g - u * np.mean(g * u, axis=-1, keepdims=True))


def _rope(y, c, s):
    a, b = np.split(y, 2, axis=-1)
    return np.concatenate([a * c - b * s, b * c + a * s], axis=-1)


def attention_and_pullback(q, k, v, cfg, length):
    """Forward grouped-query attention and its VJP, respecting the causal mask."""
    n = len(q) // length
    h = cfg['num_attention_heads']
    g = cfg['num_key_value_heads']
    d = q.shape[1] // h
    assert h % g == 0 and d % 2 == 0 and k.shape == v.shape == (n * length, g * d)
    # Construct the same FP32 RoPE tables as model.attention, also in toy tests.
    freq = cfg['rope_theta'] ** (-np.arange(0, d, 2, dtype='f') / d)
    arg = np.arange(length, dtype='f')[:, None] * freq
    c = np.cos(arg)
    s = np.sin(arg)

    def split(y):
        return y.reshape(n, length, -1, d).transpose(0, 2, 1, 3)

    def merge(y):
        return y.transpose(0, 2, 1, 3).reshape(n * length, -1)

    def shared_vjp(y):
        return y.reshape(n, g, h // g, length, d).sum(axis=2)

    qrot = _rope(split(q), c, s)
    krot = np.repeat(_rope(split(k), c, s), h // g, axis=1)
    vrep = np.repeat(split(v), h // g, axis=1)
    attn = qrot @ krot.swapaxes(-1, -2)
    attn *= float(d ** -.5)
    attn += np.triu(np.full((length, length), -np.inf, dtype='f'), k=1)
    attn -= attn.max(axis=-1, keepdims=True)
    np.exp(attn, out=attn)
    attn /= attn.sum(axis=-1, keepdims=True)

    def vjp(gradient):
        z = split(gradient)
        dv = shared_vjp(attn.swapaxes(-1, -2) @ z)
        raw = z @ vrep.swapaxes(-1, -2)
        ds = attn * (raw - np.sum(raw * attn, axis=-1, keepdims=True))
        ds *= float(d ** -.5)
        dq = ds @ krot
        dk = shared_vjp(ds.swapaxes(-1, -2) @ qrot)
        # Each RoPE pair is multiplied by the transpose of its rotation.
        return merge(_rope(dq, c, -s)), merge(_rope(dk, c, -s)), merge(dv)

    return merge(attn @ vrep), vjp


def block_vjp(x, dy, layer, cfg, length, load, mm=np.matmul):
    """Pull back dy through one block, recomputing activations on demand.

    We need no forward product by W_down, since dy is supplied by the next
    block. W_down is released before W_gate and W_up are materialized.
    """
    assert x.shape == dy.shape and len(x) % length == 0
    prefix = f'model.layers.{layer}.'
    q, k, v, o = [prefix + f'self_attn.{z}_proj' for z in 'qkvo']
    gate, up, down = [prefix + f'mlp.{z}_proj' for z in ('gate', 'up', 'down')]
    eps = cfg['rms_norm_eps']
    w1 = load(prefix + 'input_layernorm.weight')
    w2 = load(prefix + 'post_attention_layernorm.weight')
    a = norm(x, w1, eps)
    W = {s: load(s + '.weight') for s in (q, k, v, o)}
    qkv = [mm(a, W[s].T) + load(s + '.bias') for s in (q, k, v)]
    attended, attn_vjp = attention_and_pullback(*qkv, cfg, length)
    mid = x + mm(attended, W[o].T)
    del a, qkv, attended
    grad = {'residual': dy, down: dy}
    dz = mm(dy, load(down + '.weight'))
    a = norm(mid, w2, eps)
    wg = load(gate + '.weight')
    g = mm(a, wg.T)
    sigmoid = expit(g)
    grad[up] = dz * (g * sigmoid)
    wu = load(up + '.weight')
    u = mm(a, wu.T)
    grad[gate] = dz * u * (sigmoid * (1 + g * (1 - sigmoid)))
    del a, g, sigmoid, u, dz
    da = mm(grad[gate], wg)
    del wg
    da += mm(grad[up], wu)
    del wu
    dmid = dy + rms_vjp(mid, w2, eps, da)
    grad[o] = dmid
    grad[q], grad[k], grad[v] = attn_vjp(mm(dmid, W[o]))
    da = mm(grad[q], W[q])
    da += mm(grad[k], W[k])
    da += mm(grad[v], W[v])
    return dmid + rms_vjp(x, w1, eps, da), grad


def loss_vjp(x, scale, eps, labels, signs, head, vocab, mm=np.matmul):
    """Full-softmax VJP in one pass over the output table.

    The numerator excludes the target class and is accumulated in FP64 so
    that highly confident examples do not require subtracting one from p_y.
    """
    m = len(x)
    assert labels.shape == signs.shape == (m,)
    assert 0 <= labels.min() and labels.max() < vocab
    table = norm(x, scale, eps)
    best = np.full(m, -np.inf)
    target_logits = np.full(m, np.nan)
    non_target = np.zeros(m, dtype='d')
    acc = np.zeros_like(table, dtype='d')
    target_w = np.empty_like(table)
    start = 0
    for H in head:
        z = mm(table, H.T)
        ix = np.flatnonzero((labels >= start) & (labels < start + len(H)))
        col = labels[ix] - start
        target_logits[ix] = z[ix, col]
        target_w[ix] = H[col]
        new = np.maximum(best, z.max(axis=1))
        factor = np.exp(best - new)
        z -= new[:, None]
        np.exp(z, out=z)
        z[ix, col] = 0
        non_target *= factor
        non_target += z.sum(axis=1, dtype='d')
        acc *= factor[:, None]
        acc += mm(z, H)
        best = new
        start += len(H)
        del z, H
    assert start == vocab and np.isfinite(target_logits).all()
    denom = non_target + np.exp(target_logits - best)
    loss = best - target_logits + np.log(denom)
    grad = (acc - non_target[:, None] * target_w) * (signs / denom)[:, None]
    return rms_vjp(x, scale, eps, grad.astype(x.dtype)), loss


def product(pool, threads):
    """Parallelize over output columns without changing the reduction axis."""
    def mm(a, b):
        if threads <= 1 or a.size * b.shape[1] < 120_000_000:
            return a @ b
        n = b.shape[1]
        step = max(128, ((n + threads * 64 - 1) // (threads * 64)) * 64)
        output = np.empty((len(a), n), dtype=a.dtype)

        def matmul(lo):
            s = slice(lo, lo + step)
            np.matmul(a, b[:, s], out=output[:, s])

        for _ in pool.map(matmul, range(0, n, step)):
            pass
        return output

    return mm


def _fp32(a):
    t = a.astype('u4')
    t <<= 16
    return t.view('f')


def _save(path, **arrays):
    temp = path.with_suffix('.tmp.npz')
    np.savez(temp, **arrays)
    os.replace(temp, path)


def main():
    # Keep this import local so the derivative tests require no model assets.
    from env12 import A, src, D, T, V, names, emb
    from fit11 import raw, cfg
    from fit12 import sample_idx
    t0 = time.monotonic()
    cal = np.load('cal7.npy')[:CONTEXTS, :]
    assert cal.shape == (CONTEXTS, T + 1)
    y = cal[:, 1:].reshape(-1).astype('i')
    n = len(y)
    signs = np.random.default_rng(SEED).choice([-1., 1.], size=n).astype('f')
    layers = cfg['num_hidden_layers']
    assert (layers, n, D, V) == (28, 256, 3584, 152064)

    def state(j):
        a = np.load(A / f'x{j}.npy', mmap_mode='r')[:n]
        assert a.shape == (n, D) and a.dtype == np.float32
        assert np.isfinite(a).all()
        return np.ascontiguousarray(a)

    def head():
        for j in range((V + 8191) // 8192):
            p = src / emb(j, True)[-1]
            yield _fp32(np.memmap(p, '<u2', 'r').reshape(-1, D))

    threads = max(1, int(os.environ.get('FISHER_THREADS', os.getenv('STRIPS', '4'))))
    report = dict(seed=SEED, n=n, signs=signs.astype(int).tolist(),
                  inputs_sha256=hashlib.sha256(cal.tobytes()).hexdigest(),
                  objective='sum_j s_j NLL_j', dtype='float32', layers=[])
    with ThreadPoolExecutor(threads) as pool:
        mm = product(pool, threads)
        final_weight = _fp32(raw('model.norm.weight', layers - 1))
        dy, loss = loss_vjp(state(layers), final_weight, cfg['rms_norm_eps'],
                            y, signs, head(), V, mm)
        report['calibration_nll'] = float(loss.mean())
        print('head', n, 'NLL', float(loss.mean()), flush=True)
        for l in reversed(range(layers)):
            start = time.monotonic()

            def load(name):
                return _fp32(raw(name, l))

            dx, grads = block_vjp(state(l), dy, l, cfg, T, load, mm)
            assert set(grads) == set(names(l)) | {'residual'}
            assert dx.dtype == np.float32 and np.isfinite(dx).all()
            assert all(t.dtype == np.float32 and len(t) == n and np.isfinite(t).all()
                       for t in grads.values())
            assert np.array_equal(grads['residual'], dy)
            # Retain exactly the sensitivity rows used by the allocator.
            _save(A / f'grad{l}.npz', coordinates=sample_idx, **{k:g[sample_idx] for k,g in grads.items() if k != 'residual'})
            record = dict(layer=l, rms=float(np.sqrt(np.mean(dy**2, dtype='d'))),
                          seconds=round(time.monotonic() - start, 3),
                          peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            report['layers'].append(record)
            print(record, flush=True)
            dy = dx
            del grads
    report['elapsed_s'] = round(time.monotonic() - t0, 3)
    (A / 'fisher12.json').write_text(json.dumps(report, indent=2, allow_nan=False))
    print('done', report['elapsed_s'], flush=True)


if __name__ == '__main__':
    main()

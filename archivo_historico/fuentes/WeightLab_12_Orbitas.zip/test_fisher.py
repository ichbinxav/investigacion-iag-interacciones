"""CPU checks for fisher12, no checkpoints or external data needed.

Run from the program directory with
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B test_fisher.py
"""
from itertools import product as signs_all
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.special import expit, logsumexp
from model import attention, norm
from fisher12 import block_vjp, loss_vjp, product, SEED


def case(dtype='d', n=2, length=5, h=4, kv=2, d=6, mid=17, vocab=31):
    rng = np.random.default_rng(SEED)
    width = h*d
    m = n*length
    eps = 1.e-6
    cfg = dict(num_attention_heads=h, num_key_value_heads=kv,
               rms_norm_eps=eps, rope_theta=1000000.0)
    prefix = 'model.layers.0.'
    Q, K, V, O = [prefix + f'self_attn.{z}_proj' for z in 'qkvo']
    G, U, D = [prefix + f'mlp.{z}_proj' for z in ('gate', 'up', 'down')]
    shapes = {Q: (width, width), K: (kv*d, width), V: (kv*d, width), O: (width, width),
              G: (mid, width), U: (mid, width), D: (width, mid)}
    def normal(*shape):
        return rng.standard_normal(shape).astype(dtype)
    weights = {k + '.weight': normal(*shape) * float(shape[1] ** -.5)
               for k, shape in shapes.items()}
    for key in (Q, K, V):
        weights[key + '.bias'] = normal(shapes[key][0]) * .15
    for key in ('input_layernorm', 'post_attention_layernorm'):
        weights[prefix+key+'.weight'] = 1 + .2 * normal(width)
    scale = 1 + .2 * normal(width)
    head = (normal(vocab, width) * float(width**-.5)).astype(dtype)
    x = normal(m, width)
    labels = rng.integers(0, vocab, size=m)
    labels[0], labels[-1] = 0, vocab-1
    signs = rng.choice([-1., 1.], size=m).astype(dtype)

    def forward(x, shift=None):
        shift = shift or {}
        def linear(key, a):
            return a @ weights[key + '.weight'].T + weights.get(key + '.bias', 0) + shift.get(key, 0)
        a = norm(x, weights[prefix + 'input_layernorm.weight'], eps)
        z = attention(linear(Q, a), linear(K, a), linear(V, a), cfg, n, length)
        y = x + linear(O, z)
        a = norm(y, weights[prefix + 'post_attention_layernorm.weight'], eps)
        gate = linear(G, a)
        y = y + linear(D, gate * expit(gate) * linear(U, a)) + shift.get('residual', 0)
        logits = norm(y, scale, eps) @ head.T
        losses = logsumexp(logits, axis=1) - logits[np.arange(m), labels]
        return y, losses

    out, ref = forward(x)
    def backward(s):
        dy, ell = loss_vjp(out, scale, eps, labels, s, np.split(head, [1, 9, 17]), vocab)
        dx, g = block_vjp(x, dy, 0, cfg, length, weights.__getitem__)
        return dx, g, ell

    dx, g, ell = backward(signs)
    assert set(g) == set(shapes) | {'residual'} and len(g) == 8
    for key, shape in shapes.items():
        assert g[key].shape == (m, shape[0])
    assert dx.dtype == np.dtype(dtype) and all(t.dtype == dx.dtype for t in g.values())
    np.testing.assert_allclose(ell, ref, rtol=2.e-6 if dtype == 'f' else 1.e-11, atol=1.e-7 if dtype=='f' else 1.e-11)

    # Check every projection VJP and the gradients of both residuals against
    # a separate forward path, with no derivative code in common.
    tol = 2.e-3 if dtype == 'f' else 5.e-9
    step = 5.e-3 if dtype == 'f' else 2.e-5
    worst = 0.
    for key, grad in list(g.items()) + [('input', dx)]:
        for _ in range(4):
            direction = normal(*grad.shape) / float(np.sqrt(grad.size))
            def value(t):
                if key == 'input':
                    losses = forward(x + t * direction)[1]
                else:
                    losses = forward(x, {key: t * direction})[1]
                return float(np.sum(signs * losses, dtype='d'))
            finite = (value(step) - value(-step)) / (2 * step)
            analytic = float(np.sum(direction * grad, dtype='d'))
            err = abs(analytic - finite)
            worst = max(worst, err)
            assert err < tol, (key, err, finite, analytic)
    print('VJP vs. central differences', dtype, f'h={h},kv={kv}', 'max_abs', worst)

    # The first prediction of the first window cannot depend on any later
    # row nor on the second context.
    point = np.zeros(m, dtype=dtype)
    point[0] = 1
    dx0, g0, _ = backward(point)
    for grad in (dx0, *g0.values()):
        assert not np.any(grad[1:])
    if m == 4 and dtype == 'd':
        # Complete 2**m sign law. Aggregate the gradient over all positions
        # and channels for a fixed perturbation, then square once per probe.
        e = {k: normal(*g[k].shape) for k in (Q, K, O, G, D)}
        def sketch(s):
            _, signed, _ = backward(s)
            return np.array([np.sum(signed[k] * e[k]) for k in e])
        direct = np.stack([sketch(t) for t in np.eye(m)])
        probes = np.stack([sketch(np.array(t)) for t in signs_all((-1., 1.), repeat=m)])
        analytic = direct.T @ direct
        estimate = probes.T @ probes / len(probes)
        np.testing.assert_allclose(estimate, analytic, rtol=1.e-11, atol=1.e-11)
        print('All signs', len(probes), 'Gram max_abs', float(abs(estimate-analytic).max()))


def test_products():
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal((256, 512), dtype='f')
    w = rng.standard_normal((1024, 512), dtype='f')
    with ThreadPoolExecutor(4) as pool:
        mm = product(pool, 4)
        for B in (w.T, w.T.copy()):
            np.testing.assert_allclose(mm(x, B), x @ B, atol=2.e-4, rtol=2.e-5)
    print('FP32 column strips verified in both memory orders')


def test_confident():
    x = np.array([[1., 0.]], dtype='f')
    W = np.array([[20., 0.], [0., 1.]], dtype='f')
    dx, ell = loss_vjp(x, np.ones(2, 'f'), 1.e-6, np.array([0]), np.ones(1, 'f'),
                       [W[:1], W[1:]], 2)
    assert ell[0] > 0 and dx[0, 1] > 0
    print('high-confidence target, loss', float(ell[0]), 'gradient', float(dx[0, 1]))


if __name__ == '__main__':
    case()
    case(n=1, length=4, kv=1)
    case('f', n=2, length=7, h=6, kv=2, d=8, mid=45)
    test_products()
    test_confident()

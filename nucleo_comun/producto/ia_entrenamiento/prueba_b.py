import json, time, sys, numpy as np; sys.path.insert(0, '../..'); from nucleo import cota
t0 = time.time(); T, E, H = 300, 27, 16; rng = np.random.default_rng(7)
CONF = [(lr, wd) for lr in (.03, .2, 1.2) for wd in (0, 3e-3, 3e-2)]; K = len(CONF)
def curvas():
    """Aciertos en validacion [tarea, configuracion, epoca]: red de una capa, por lotes, con impulso."""
    d, n, m = 12, 160, 400; Xs, Ys = [], []
    for t in range(T):
        X = rng.normal(size=(n + m, d)); a = rng.normal(size=(d, 3)); a[rng.random(d) < rng.uniform(0, .7)] = 0
        s = np.tanh(X @ a * rng.uniform(.3, 2)) @ rng.normal(size=3) + rng.uniform(0, 1) * X @ rng.normal(size=d) / 3
        y = s > np.median(s); y ^= rng.random(n + m) < rng.uniform(0, .25); Xs.append(X); Ys.append(y * 1.)
    X = np.array(Xs, np.float32); Y = np.array(Ys, np.float32)
    lr = np.array([c[0] for c in CONF], np.float32)[None, :, None, None]; wd = np.array([c[1] for c in CONF], np.float32)[None, :, None, None]
    A = np.repeat(rng.normal(size=(T, 1, d + 1, H)).astype(np.float32) / 3.5, K, 1); B = np.repeat(rng.normal(size=(T, 1, H + 1, 1)).astype(np.float32) / 4, K, 1)
    mA, mB = np.zeros_like(A), np.zeros_like(B); u = np.ones((T, 1, n + m, 1), np.float32); X1 = np.concatenate([X[:, None], u], 3); V = np.zeros((T, K, E))
    for e in range(E):
        p = rng.permutation(n)
        for b in range(0, n, 40):
            i = p[b:b + 40]; x = X1[:, :, i]; h = np.tanh(x @ A); h1 = np.concatenate([h, np.ones((T, K, 40, 1), np.float32)], 3); q = 1 / (1 + np.exp(-np.clip(h1 @ B, -30, 30)))
            r = (q - Y[:, None, i, None]) / 40; gB = h1.transpose(0, 1, 3, 2) @ r + wd * B; gA = np.broadcast_to(x, (T, K, 40, d + 1)).transpose(0, 1, 3, 2) @ (r @ B[:, :, :-1].transpose(0, 1, 3, 2) * (1 - h * h)) + wd * A
            mA = .9 * mA + gA; mB = .9 * mB + gB; A = A - lr * .3 * mA; B = B - lr * .3 * mB
        xv = X1[:, :, n:]; h = np.tanh(xv @ A); z = h @ B[:, :, :-1] + B[:, :, -1:]; V[:, :, e] = ((z[..., 0] > 0) == (Y[:, None, n:] > .5)).mean(2)
    return V
def margen(v, m, e0):                    # propia: se elimina quien va m puntos por detras del primero, desde la epoca e0
    viva = np.ones(K, bool); c = 0
    for e in range(E):
        c += viva.sum()
        if e + 1 >= e0:
            b = v[viva, e].max(); viva &= v[:, e] >= b - m
            if viva.sum() == 1: return np.flatnonzero(viva)[0], c        # el superviviente ya no necesita competir
    return np.flatnonzero(viva)[v[viva, -1].argmax()], c
def mitades(v, r0, eta):                 # reduccion sucesiva
    viva = np.arange(K); c = 0; e = 0; r = r0
    while True:
        r = min(r, E); c += len(viva) * (r - e); e = r; o = viva[np.argsort(-v[viva, r - 1], kind='stable')]
        if r == E or len(viva) == 1: return o[0], c
        viva = o[:max(1, int(np.ceil(len(viva) / eta)))]; r = int(np.ceil(r * eta))
        if len(viva) == 1: return viva[0], c
def corto(v, r): return v[:, r - 1].argmax(), K * r   # todas, pocas epocas
def fija(v, k): return k, 0
def evalua(f, V):
    r = [f(v) for v in V]; return np.array([v[:, -1].max() - v[k, -1] > .01 + 1e-9 for v, (k, _) in zip(V, r)]), np.array([c for _, c in r]), np.array([v[:, -1].max() - v[k, -1] for v, (k, _) in zip(V, r)])
if __name__ == '__main__':
    V = curvas(); np.save('curvas_b.npy', V.astype(np.float32)); D, X = V[:150], V[150:]; out = {'segundos_curvas': time.time() - t0, 'aciertos_medios_finales': V[:, :, -1].mean(0).tolist()}
    fam = {'margen': [(m, e0) for m in (.01, .02, .03, .04, .06, .08, .12) for e0 in (1, 2, 3, 5, 8, 12)], 'mitades': [(r, eta) for r in (1, 2, 3, 5, 7, 9, 12, 15, 18, 21, 24) for eta in (1.5, 2, 3, 4)], 'corto': [(r,) for r in (3, 6, 9, 12, 15, 18, 21, 24, 26, 27)], 'fija': [(k,) for k in range(K)]}
    F = dict(margen=margen, mitades=mitades, corto=corto, fija=fija)
    for n, ps in fam.items():
        L = []
        for p in ps:
            f, c, _ = evalua(lambda v: F[n](v, *p), D); L.append((float(c.mean()), float(f.mean()), cota(int(f.sum()), len(f), .05 / len(ps)), p))
        ok = [l for l in L if l[2] <= .10]; s = min(ok) if ok else None; blando = min([l for l in L if l[1] <= .10], default=None)
        out[n] = {'mejor_fallo_ajuste': min(L, key=lambda l: l[1])}
        for q, l in (('certificada', s), ('sin_certificar', blando)):
            if l:
                f, c, reg = evalua(lambda v: F[n](v, *l[3]), X); out[n][q] = dict(param=l[3], ajuste=l[:3], examen_coste=float(c.mean() / (K * E)), examen_fallo=float(f.mean()), perdida_media=float(reg.mean()), perdida_max=float(reg.max()))
        json.dump(out, open('res_b.json', 'w'), indent=1)
    out['segundos'] = time.time() - t0; json.dump(out, open('res_b.json', 'w'), indent=1); print(json.dumps(out))

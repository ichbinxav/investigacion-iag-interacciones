"""Cota por capas: se parte H en grupos y se suman sus cotas, E[T] >= suma_j suma_t (w(Gj) - C_t^{Gj})+ . Vale para cualquier particion."""
import numpy as np, importlib.util, os
s = importlib.util.spec_from_file_location('foco', os.path.join(os.path.dirname(os.path.abspath(__file__)), '13_foco.py')); F = importlib.util.module_from_spec(s); s.loader.exec_module(F)
def cg(H, w, g):
    c = np.sort(w[g] @ H[g])[::-1]; return float(np.maximum(0, w[g].sum() - np.concatenate([[0], np.cumsum(c)])).sum())
def capas(H, w, r, prof=6, intentos=24):
    "parte en dos mientras la suma suba; cortes: por densidad y por carga vista desde el grupo"
    HF = H.astype(np.float32); mu = H.mean(1)
    def parte(g, p):
        b = cg(HF, w, g)
        if p == 0 or len(g) < 4: return b
        c = w[g] @ HF[g]; car = (HF[g] @ c) / (mu[g] * H.shape[1]); mx = (HF[g] * c).max(1); m = (b, None)
        for v in (mu[g], car, mx, HF[g][:, c.argmax()]):
            for q in np.linspace(.1, .9, intentos // 4):
                k = v > np.quantile(v, q) if v is not None else None
                if 0 < k.sum() < len(g):
                    x = cg(HF, w, g[k]) + cg(HF, w, g[~k])
                    if x > m[0]: m = (x, k)
        return b if m[1] is None else max(m[0], parte(g[m[1]], p - 1) + parte(g[~m[1]], p - 1))
    return parte(np.arange(len(H)), prof)
if __name__ == '__main__':
    P, T, H, w = F.cortas(); r = np.random.default_rng(0)
    for n, v in (('plano', np.full(len(H), 1 / len(H))), ('2^-bits', w)): print(n, 'cota simple', round(F.cota(v @ H), 2), 'por capas', round(capas(H, v, r), 2), 'codicioso', round(F.codicioso(H, v)[1], 2), 'azar', round(float((v / H.mean(1)).sum()), 2))
    # comprobacion exhaustiva: la cota por capas nunca supera al optimo (4 puntos)
    s = importlib.util.spec_from_file_location('ex', os.path.join(os.path.dirname(os.path.abspath(__file__)), '13_exhaustivo.py'))
    import itertools as it
    S = np.array([[(m >> i) & 1 for i in range(4)] for m in range(1, 16)], bool); TT = np.array([[1 + np.argmax(q[list(o)]) for q in S] for o in it.permutations(range(4))]); mal = 0
    for _ in range(3000):
        w = r.dirichlet(np.full(15, .3)); mal += capas(S, w, r) > (TT @ w).min() + 1e-6
    print('violaciones en 3000 repartos', mal)

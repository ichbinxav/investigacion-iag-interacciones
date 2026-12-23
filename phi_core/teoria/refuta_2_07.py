"""Refutacion del 07: (a) teoremas 1 y 2 con casos al azar propios (emparejamiento, no ordenes); (b) rival que falta: la pieza dentro de la gramatica pero pagando c operaciones."""
import importlib.util, os, sys, itertools as it, random, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('e7', os.path.join(AQ, '07_experimento.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
r = random.Random(5); mal = 0
for _ in range(20000):
    n = r.randint(1, 9); viv = [t for t in range(1, n + 1) if t == 1 or r.random() < .6]; pl = [t + r.randint(0, 4) for t in viv]; tau = sorted(r.randint(1, 15) for _ in range(r.randint(0, 5)))
    con = all(sum(p <= y for p in pl) + sum(t <= y for t in tau) <= y for y in range(1, 40)); T = pl + tau; pos = {}       # viable? por emparejamiento de verdad
    def mete(i, vis):
        for x in range(1, T[i] + 1):
            if x not in vis:
                vis.add(x)
                if x not in pos or mete(pos[x], vis): pos[x] = i; return True
        return False
    mal += con != all(mete(i, set()) for i in range(len(T)))
print('teorema 1, 20000 casos al azar, fallos', mal)
M = e.M
def enumera(hojas, cmax):
    "hojas = [(valor, usa pieza, coste)]; por coste total = operaciones + costes de hoja; solo se pagan conductas distintas"
    vis = np.zeros(0, M); niv = []; sal = []
    for n in range(cmax + 1):
        h = [x for x in hojas if x[2] == n]; VV = [np.array([x[0] for x in h]).T] if h else []; PP = [np.array([x[1] for x in h])] if h else []
        for i in range(n):
            (a, p), (b, q) = niv[i], niv[n - 1 - i]
            if a.shape[1] == 0 or b.shape[1] == 0: continue
            for op in range(3):
                A, B = a[:, :, None], b[:, None, :]; VV.append((A + B if op == 0 else A - B if op == 1 else A * B).reshape(3, -1)); PP.append((p[:, None] | q[None, :]).ravel())
        V = np.concatenate(VV, 1); P = np.concatenate(PP).astype(bool); c = e.clave(V); _, ix = np.unique(c, return_index=True); ix.sort(); ix = ix[~np.isin(c[ix], vis)]
        niv.append((V[:, ix], P[ix])); vis = np.r_[vis, c[ix]]; sal.append((c[ix], P[ix], np.full(len(ix), n)))
    return [np.concatenate(z) for z in zip(*sal)]
base = [(e.X, False, 0), (e.Y, False, 0), (e.U, False, 0)]; W = e.X * e.X + e.Y * e.Y
ca, _, na, *_ = e.enumera([(e.X, False), (e.Y, False), (e.U, False)], 5); ra = np.arange(1, len(ca) + 1); cb, q, nb, *_ = e.enumera([(e.X, False), (e.Y, False), (e.U, False), (W, True)], 4); q = q.astype(bool)
nu = cb[q & (nb <= 3)]; nu = nu[~np.isin(nu, ca)]; vj = ca[na <= 4]; rv = ra[na <= 4]; B = cb[q]; inf = 10 ** 9
def pon(nom, c, t):
    o = np.argsort(c); c, t = c[o], t[o]
    def mira(x): k = np.searchsorted(c, x).clip(0, len(c) - 1); return np.where(c[k] == x, t[k], inf)
    v, w = mira(vj), mira(nu); fv, fn = (v <= 2000).mean(), (w <= 2000).mean(); f0 = (rv <= 2000).mean(); z = v / rv
    print(f'{nom:28} peor razon viejas {z.max():9.2f} mediana {np.median(z):5.2f} | resueltas con 2000: viejas {fv:.3f} (sin pieza {f0:.3f}) nuevas {fn:.3f} | conviene frente a no anadir si q > {(f0 - fv) / (f0 - fv + fn):.2f} | media con q=.3/.5: {.7*fv+.3*fn:.3f} {.5*fv+.5*fn:.3f}', flush=True)
for ep in (.1, .25, 1.): d, h = e.peaje(ra, len(B), ep); c, t = e.une(ca, d[:len(ca)], B, h); pon(f'peaje {ep}', c, t)
for co in (0, 1, 2, 3):
    c, p, n = enumera(base + [(W, True, co)], 5 if co else 4); pon(f'gramatica, pieza cuesta {co}', c, np.arange(1, len(c) + 1))

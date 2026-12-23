"""Prueba que faltaba: util/prueba_cuentas.py anula _cuenta, asi que nunca comprueba _rellena (piezas que se completan con los datos del mundo).
Aqui: evidencia dato a dato (regla de la cadena), escrita aparte, frente a la que devuelve ajusta() entera; y prediccion de dist() frente a la misma cuenta.
Uso: prueba_rellena.py carpeta_maquina modulo semilla casos"""
import sys, importlib, math; sys.path.insert(0, sys.argv[1]); import numpy as np
N = importlib.import_module(sys.argv[2]); sys.modules['motor'] = N
src = open(sys.argv[1] + '/util/prueba_cuentas.py').read().split('r=np.random.default_rng(int(sys.argv[1]))')[0].split('\n', 1)[1].replace('sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))));', ''); exec(src)
def paso(m, h, x):
    "(pieza, casilla, valor que sale con cada v) o (None, valor fijo o None si no se sabe)"
    f, d = h[1], h[2]; val = lambda k: (lambda z: None if z == 5 else z)(uval(m, k, x))
    def pz(u): k, v = m.defs[u - 76]; return k, tuple(int(x[j]) for j in v)
    if f == 'pieza': k, g = pz(d[0]); return k, g, [(v + d[1]) % 5 for v in range(5)]
    if f == 'app': k, g = pz(d[0]); return k, g, [int(x[(v + d[1]) % 5]) for v in range(5)]
    if f == 'gp':
        b = val(d[2]); k, g = pz(d[1]); return (None, None, None) if b is None else (k, g, [int(N.GG[d[0]][v, b]) for v in range(5)])
    if f in ('pg', 'pt'):
        k, u, (hh, c1, c, q) = d[:3]; a = val(u)
        if a is None: return None, None, None
        g = [int(x[j]) for j in N.PERM[m.lib[k].n - 1][q]]; g.insert(hh, (a + c1) % 5); return k, tuple(g), [(v + c) % 5 for v in range(5)]
    r = d[1] if cond(d[0], x) else d[2]
    if r[0] >= 76: k, g = pz(r[0]); return k, g, [(v + r[1]) % 5 for v in range(5)]
    a = val(r[0]); return None, None, None if a is None else (a + r[1]) % 5
r = np.random.default_rng(int(sys.argv[3])); L = W.biblioteca(r); res = {}
for caso in range(int(sys.argv[4])):
    m = N.Maquina('inventora', caso)
    for T in [L[i] for i in (0, 3, 4)]: z = np.zeros(T.shape + (5,)); q = r.random(T.shape) < .7; v = T[q]; z[q] = np.where(np.arange(5) == v[:, None], math.log(.93), math.log(.0175)); m.lib.append(N.Pieza(z, 2.))
    m.nuevo_mundo(); m.e = float(r.choice([.004, .05, .1, .15])); n = [40, 75, 170][caso % 3]; u = [W.usa(L[4], (0, 3), 1), W.usa(L[0], (0, 1, 2), 2), W.mete(W.usa(L[3], (1, 2), 0), r)][caso // 3 % 3]
    X, y = datos(r, n, lambda x: u(x[:5], None, 0, 0), m.e); Q = datos(r, 25, lambda x: 0, 0.)[0]; U = m.vals(X); UQ = m.vals(Q); H = m.ajusta(X, y, U); lh, lm = math.log(1 - m.e + m.e / 5), math.log(m.e / 5)
    for h in H:
        if h[1] not in N.CP: continue
        s = ll(m, (0, h[1], h[2][:N.CP[h[1]]]), X[:0], y[:0]); C = {}
        def pred(x):
            k, g, I = paso(m, h, x)
            if k is None: return None, None, np.full(5, .2) if I is None else np.where(np.arange(5) == I, math.exp(lh), math.exp(lm))
            c = C.setdefault((k, g), m.lib[k].P[g] / m.lib[k].P[g].sum()); M_ = np.where(np.array(I)[:, None] == np.arange(5), math.exp(lh), math.exp(lm)); return (k, g), M_, c @ M_
        for x, t in zip(X, y):
            c, M_, p = pred(x); s += math.log(p[t])
            if c: C[c] = C[c] * M_[:, t]; C[c] /= C[c].sum()
        D_ = m.dist([(1., *h[1:])], Q, UQ); D_ = D_ * (1 - m.e) + m.e / 5; dp = max(np.abs(D_[i] - pred(x)[2]).max() for i, x in enumerate(Q))
        a = res.setdefault(h[1], [0, 0., 0., None]); a[0] += 1; a[2] = max(a[2], float(dp))
        if abs(h[0] - s) > abs(a[1]): a[1] = float(h[0] - s); a[3] = (caso, n, m.e)
print('familia: hipotesis, mayor desacuerdo en nats, mayor desacuerdo al predecir, caso'); [print(' ', k, v) for k, v in res.items()]

"""Enchufe de los gemelos en el nucleo (sin tocar nucleo.py) y prueba con universos propios, inventados aqui."""
import sys, os, time, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, nucleo
class PhiGem(nucleo.PhiCore):
    def nuevo(s, f): super().nuevo(f); s.quien = s.G = None; s.par = []; s.cuenta = [0, 0]
    def _clave(s, Z, u): return tuple(x if t == 'entero' else round(x / s.esc[j] * 20) for c, z in zip(s.C[:5], Z) for j, (t, x) in enumerate(zip(s.forma['salida'], c[1].predice(z, u))))
    def _apunta(s, k, u, o):
        for v, q in s.G.get(k, []):
            if v != u and any(a != b if t == 'entero' else abs(a - b) > .3 * e for a, b, t, e in zip(o, q, s.forma['salida'], s.esc)): s.par.append((sum(a != b for a, b in zip(u, v)), k, u, v)); s.cuenta[1] += 1
        s.G.setdefault(k, []).append((u, o))
    def _prueba(s):
        if len(s.C) < 2 or not s.op['elige']: return s._u()
        if s.quien is not s.C:                                    # leyes nuevas: los gemelos que ya hay en la historia salen gratis
            s.quien, s.G, s.par, s.k = s.C, {}, [], None
            for e in s.E:
                Z = [c[1].inicia(e[0][1]) for c in s.C[:5]]
                for u, o in e[1:]: s._apunta(s._clave(Z, u), u, o); Z = [c[1].avanza(z, u, o) for c, z in zip(s.C[:5], Z)]
        elif s.k is not None and len(s.E[-1]) > 1: s._apunta(s.k, *s.E[-1][-1])
        q = s.par and min(s.par, key=lambda p: p[0]); u = None
        if s.r.random() < .4:
            if q and q[0] > 1: w = s.r.random(len(q[2])) < .5; u = tuple(a if x else b for a, b, x in zip(q[2], q[3], w))   # mestizo: acorta la diferencia
            else: u = next((v for v in (s._u() for _ in range(40)) if s._clave(s.zs, v) in s.G), None)                        # gemelo nuevo
        s.cuenta[0] += u is not None; u = u or super()._prueba(); s.k = s._clave(s.zs, u); return u
class Ley:
    "(a x_i + b x_j + c [pieza]) mod 11; fallos al azar con probabilidad e"
    def __init__(s, lin, g, e): s.lin, s.g, s.e = lin, g, e; s.bits = 13. + (0 if g is None else 14.)
    def inicia(s, o): return 0
    def avanza(s, z, u, o): return 0
    def predice(s, z, u): i, j, a, b = s.lin; return (int((a * u[i] + b * u[j] + (0 if s.g is None else s.g[3] * bool(PIEZA[s.g[0]](u[s.g[1]], u[s.g[2]])))) % 11),)
    def logp(s, z, u, o): return math.log(1 - s.e) if o == s.predice(z, u) else math.log(s.e / 10)
    def texto(s): return f'{s.lin} {s.g}'
PIEZA = {**{f'rara{t}': (lambda x, y, t=t: (x >= t) & (y >= t)) for t in (5, 6, 7, 8)}, 'igual': lambda x, y: x == y, 'media': lambda x, y: x > y}
class Juguete:
    "lenguaje de trabajo fijo (sin reloj): todas las leyes lineales de dos mandos y, sobre las 3 mejores, todas las piezas de dos mandos libres"
    nombre = 'juguete'
    def aplica(s, f): return True
    def ajusta(s, E, f, mem, seg):
        X = np.array([u for e in E for u, _ in e[1:]]); y = np.array([o[0] for e in E for _, o in e[1:]]); n, d = X.shape; R = []; v = np.arange(1, 11)
        for i in range(d):
            for j in range(i):
                A = ((X[:, i, None, None] * v[:, None] + X[:, j, None, None] * v - y[:, None, None]) % 11 == 0).sum(0); R += [(int(A[a, b]), (i, j, a + 1, b + 1)) for a, b in np.argwhere(A >= max(A.max() - 1, 1))]
        R = sorted(R, reverse=True)[:5]; Q = [(c, l, None) for c, l in R]
        for _, l in R[:3]:
            e = (y - l[2] * X[:, l[0]] - l[3] * X[:, l[1]]) % 11
            for p in range(d):
                for q in range(d):
                    if len({p, q, l[0], l[1]}) < 4: continue
                    for t, g in PIEZA.items():
                        if t != 'media' and q > p: continue
                        w = g(X[:, p], X[:, q]); c = np.bincount(e[w], minlength=11); c[0] = 0; Q.append((int(c.max() + (e[~w] == 0).sum()), l, (t, p, q, int(c.argmax()))))
        Q.sort(key=lambda z: -(z[0] - (3 if z[2] else 0))); return [Ley(l, g, (n - c + .5) / (n + 1)) for c, l, g in Q[:8]]
class U:
    "y = (a x0 + b x1 + c [pieza]) mod 11, sin memoria, d mandos. La pieza mira dos mandos que la parte facil no usa"
    tol = 0
    def __init__(s, k, tipo, d=10):
        r = np.random.default_rng([k, 1212]); s.forma = dict(entrada=[(0, 9, True)] * d, salida=['entero']); p = [int(i) for i in r.permutation(d)[:4]]; a, b, c = (int(i) for i in r.integers(1, 11, 3)); g = PIEZA[tipo]
        s.f = lambda u: (int((a * u[p[0]] + b * u[p[1]] + c * bool(g(u[p[2]], u[p[3]]))) % 11),)
    def limpio(s, u): return s.f(u)
    step = limpio
    def reset(s): return (0,)
if __name__ == '__main__':
    # uso: tipo a b n real|juguete
    tipo, a, b, n, real = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5] == 'real'
    L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x if type(l).__name__ in ('Programas', 'Enteros')] if real else [Juguete()]; T = {'nucleo': [], 'gemelos': []}
    for k in range(a, b):
        for nom, C in (('nucleo', nucleo.PhiCore), ('gemelos', PhiGem)):
            t = time.time(); m = C(L, semilla=k, seg=.8); r = nucleo.examina(U(k, tipo, 6 if real else 10), m, n=n); T[nom].append(r['acierto'])
            if real: print(tipo, k, n, nom, round(r['acierto'], 3), r['estado'], getattr(m, 'cuenta', ''), round(time.time() - t, 1), 's', r['ley'][:90], flush=True)
    x, y = (np.array(T[q]) for q in ('nucleo', 'gemelos')); print(f"{tipo:6s} n={n} mundos={len(x)} acierto {x.mean():.3f} -> {y.mean():.3f}; perfectos {(x == 1).sum()} -> {(y == 1).sum()}; mejor en {(y > x).sum()}, peor en {(y < x).sum()}", flush=True)

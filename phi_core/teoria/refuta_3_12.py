"""Refutador 3, resultado 12. Rival que faltaba: el aprendizaje de juntas de siempre DENTRO de una fibra (salta de fibra tras 8 iguales y luego biseca), sin 'grupos de gemelos' por muchas fibras."""
import sys, os, importlib.util, numpy as np
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('x', os.path.join(A, '12_experimento.py')); X = importlib.util.module_from_spec(s); s.loader.exec_module(X)
def junta(m, n, k, r):
    m.tope = n; S = set(); h = int(r.integers(X.H)); vis = []; c = 0
    try:
        while True:
            x = r.integers(0, 2, m.d)
            if vis:
                x0, a0 = vis[r.integers(len(vis))]
                for i in S: x[i] = x0[i]
            y = m.f(h, x); c += 1
            if not vis: vis = [(x, y)]; continue
            if y == a0:
                if not S and c >= 8: h, vis, c = int(r.integers(X.H)), [], 0
                continue
            b, D = x, np.nonzero(x != x0)[0]; lo, al, yb = x0.copy(), a0, y
            while len(D) > 1:
                w = lo.copy(); M = D[:len(D)//2]; w[M] = b[M]; v = m.f(h, w)
                if v != al: b, yb, D = w, v, M
                else: lo, D = w, D[len(D)//2:]
            S.add(int(D[0])); vis = [(lo, al), (b, yb)]
    except StopIteration: pass
    return tuple(sorted(S))
R = int(sys.argv[1]); GR = sys.argv[2:]; P = dict(salta=X.salta, junta=junta, gem2=X.POL['gem2'], gem3=X.gemelos)
for d, k, q, B in [z for z in ((20, 3, 1., (20, 40, 80)), (20, 3, .2, (40, 80, 160)), (60, 5, .5, (80, 160, 320))) if not GR or str(z[0]) in GR]:
    for tipo in ('y', 'xor', 'tabla'):
        for nom, f in P.items():
            if d == 60 and nom == 'salta': continue
            o = []
            for n in B:
                ok = 0
                for s in range(R): r = np.random.default_rng([12, s, d, k]); m = X.Mundo(r, d, k, tipo, q, 0.); ok += tuple(map(int, f(m, n, k, r))) == tuple(map(int, m.S))
                o.append(round(100 * ok / R))
            print(d, k, q, tipo, f'{nom:6s}', B, o, flush=True)
# T2 y T3 por cuenta propia: todos los repartos de n<=24 en grupos, peor mundo de una familia de mundos (fraccion activa a, probabilidad p del valor raro)
def repartos(n, m):
    if n == 0: yield (); return
    for i in range(min(n, m), 0, -1):
        for z in repartos(n - i, i): yield (i, *z)
for rho in (.05, .15, .25, .4, .45):
    Wd = [(rho / (2*p*(1-p)), p) for p in np.linspace(.05, .5, 40) if rho / (2*p*(1-p)) <= 1]; F = {i: np.array([a * (1 - p**i - (1-p)**i) for a, p in Wd]) for i in range(1, 25)}
    for n in (12, 18, 24): b = max((1 - np.prod([1 - F[i] for i in z], 0)).min() if True else 0 for z in repartos(n, n)); t = (1 - (1 - F[3])**(n//3)).min(); q = (1 - (1 - F[2])**(n//2)).min(); print('rho', rho, 'n', n, 'mejor reparto', round(b, 5), 'trios', round(t, 5), 'parejas', round(q, 5), 'trios optimos', b <= t + 1e-9, flush=True)

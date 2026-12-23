"""Problema 28: la ley de los lugares escondidos como un lenguaje mas de PHI CORE, y su prueba.
uso: 28_enchufe.py modo semilla_ini semilla_fin [ruido] [escondidos]   modo: sin | visible | cosas | solo_cosas | solo_visible"""
import importlib.util, itertools, math, os, sys, time
A = os.path.dirname(os.path.abspath(__file__))
def trae(r):
    s = importlib.util.spec_from_file_location('m' + str(abs(hash(r))), r); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
class Modelo:
    def __init__(s, T, n, eps, col): s.T, s.n, s.eps, s.col = T, n, eps, col; s.bits = len(T[0]) * math.lgamma(len(T) + 1) / math.log(2)
    def inicia(s, o): return tuple(o) + (None,) * (len(s.T) - s.n)
    def _pasa(s, z, u):
        y = [None] * len(s.T)
        for p, x in enumerate(z):
            q = s.T[p][u[0]]
            if q is not None: y[q] = x
        return y
    def avanza(s, z, u, o): return tuple(o) + tuple(s._pasa(z, u)[s.n:])
    def predice(s, z, u): return tuple(s.col[0] if x is None else x for x in s._pasa(z, u)[:s.n])
    def logp(s, z, u, o):
        c = len(s.col) + 1; return sum(-math.log(c) if x is None else math.log((1 - s.eps) * (x == v) + s.eps / c) for x, v in zip(s._pasa(z, u), o))
    def texto(s): return f'{s.n} lugares a la vista y {len(s.T) - s.n} escondidos; mudanzas {s.T}'
class Cosas:
    def __init__(s, escondidos=True): s.esc = escondidos; s.nombre = 'cosas' if escondidos else 'copia visible'
    def aplica(s, f): return len(f['entrada']) == 1 and f['entrada'][0][2] and f['entrada'][0][1] - f['entrada'][0][0] < 6 and f['entrada'][0][0] == 0 and all(t == 'entero' for t in f['salida'])
    def ajusta(s, E, f, mem, seg):
        n, a, fin = len(f['salida']), f['entrada'][0][1] + 1, time.time() + seg; memo = {}
        U = [tuple(u[0] for u, _ in e[1:]) for e in E]; O = [[o for _, o in e] for e in E]; col = sorted({v for e in O for o in e for v in o}, key=lambda v: -sum(o.count(v) for e in O for o in e))
        if len(col) < 2 or len(col) > 40: return []
        def sigue(w):
            if w not in memo:
                L = len(w); P = [(O[i][t], O[i][t + L], i) for i in range(len(E)) for t in range(len(U[i]) - L + 1) if U[i][t:t + L] == w]
                if time.time() > fin or len({i for *_, i in P}) < 4 or len(P) < 8: memo[w] = None
                else:
                    R = []
                    for x in range(n):
                        c = [v for v in range(n) if sum(p[x] == q[v] for p, q, _ in P) >= .8 * len(P)]; R.append(c[0] if len(c) == 1 else -1 if not c else None)
                    memo[w] = R
            return memo[w]
        def D(w, x): d = sigue(w); return None if d is None else d[x]
        nom = [(x, ()) for x in range(n)]; sal = [[((), x)] for x in range(n)]; T = []; p = 0; R = [r for l in (1, 2, 3) for r in itertools.product(range(a), repeat=l)]
        while p < len(nom) and len(nom) < n + 12:
            x, w0 = nom[p]; T.append([None] * a)
            for u in range(a):
                w = w0 + (u,); d = D(w, x)
                if d is not None and d < 0 and s.esc:
                    d = None; falta = False
                    for q in range(n, len(nom)):
                        V = [D(w + r, x) == v for r, v in sal[q] if D(w + r, x) is not None]
                        if not V: falta = True
                        elif 2 * sum(V) > len(V): d = q; break
                    if d is None and not falta:
                        S = [(r, D(w + r, x)) for r in R if (D(w + r, x) or 0) >= 0 and D(w + r, x) is not None]
                        if S: d = len(nom); nom.append((x, w)); sal.append(S)
                T[p][u] = None if d is None or d < 0 else d
            p += 1
        T += [[None] * a] * (len(nom) - len(T)); return [Modelo(T, n, .02, col), Modelo(T, n, .25, col)]
if __name__ == '__main__':
    N = trae(os.path.join(A, '..', 'nucleo.py')); C = trae(os.path.join(A, '28_cosas.py')); modo, i, j = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ru = float(sys.argv[4]) if len(sys.argv) > 4 else 0.; k = int(sys.argv[5]) if len(sys.argv) > 5 else 2; S = []
    for sem in range(i, j):
        L = [] if modo.startswith('solo') else [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x]
        if 'cosas' in modo: L.append(Cosas())
        if 'visible' in modo: L.append(Cosas(False))
        M = N.PhiCore(L, semilla=sem, seg=.25); r = N.examina(C.Mundo(1000 + sem, k=k, ruido=ru), M, 300); S.append(r['acierto']); print(modo, sem, round(r['acierto'], 3), r['estado'], r['lenguaje'], r['ley'][:110], r['errores'][:1], r['seg'], flush=True)
    print(modo, 'ruido', ru, 'k', k, 'media', round(sum(S) / len(S), 3), 'min', round(min(S), 3), 'mundos', len(S))

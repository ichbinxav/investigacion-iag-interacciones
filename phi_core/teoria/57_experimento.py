"""Biblioteca de N piezas con novedad k: cuantas metas se encuentran antes que sin biblioteca. Coste = cadenas escritas, b+b^2+...+b^L."""
import importlib.util, os, random, numpy as np, sys
s = importlib.util.spec_from_file_location('e', os.path.join(os.path.dirname(os.path.abspath(__file__)), '57_exhaustivo.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
n = 7; G = [tuple(range(1, n)) + (0,), (1, 0) + tuple(range(2, n))]; d = e.bola(G, n); r = random.Random(3); b = 2
W = lambda b, L: L if b == 1 else (b ** (L + 1) - b) / (b - 1)
por = {}
for f, c in d.items(): por.setdefault(c, []).append(f)
print('diametro', max(d.values()), 'tamano por coste', [len(por[c]) for c in sorted(por)])
if 'techo' in sys.argv:
  print('k = novedad maxima; techo = b^2+...+b^k (T4). % de metas que mejoran (5 bibliotecas)')
  for k in (2, 3, 4, 6, 8):
    T = sum(b ** j for j in range(2, k + 1))
    for N in sorted({1, 2, 4, 8, 16, min(T - 1, 40), T}):
        if N > 60: continue
        gan = []; mej = []; lg = []
        for _ in range(5):
            P = [r.choice(por[k])]; pool = [f for c in range(2, k + 1) for f in por[c] if f != P[0]]; P += r.sample(pool, min(N - 1, len(pool)))
            dp = e.bola(G + P, n); q = np.array([W(b, d[f]) / W(b + N, dp[f]) for f in d if d[f]]); gan.append((q > 1).mean()); mej.append(q.max()); lg.append(np.log2(q).mean())
        print('k', k, 'N', N, 'techo', T, '| mejoran %.1f%%' % (100 * np.mean(gan)), '| mejor factor %.2f' % max(mej), '| log2 factor medio %.2f' % np.mean(lg), flush=True)
# historias resueltas -> elegir 2 piezas -> metas nuevas de la misma fuente
def corre(w):
    f = tuple(range(n))
    for x in w: f = tuple(G[x][y] for y in f)
    return f
def palabra(f, C={}):
    if not C:
        C[tuple(range(n))] = (); q = [tuple(range(n))]
        for h in q:
            for i, g in enumerate(G):
                z = tuple(g[x] for x in h)
                if z not in C: C[z] = C[h] + (i,); q.append(z)
    return C[f]
def elige(H, nota):
    H = [list(w) for w in H]; P = []
    for _ in range(2):
        u = {}
        for w in H:
            fin = {}
            for i in range(len(w)):
                for L in range(2, 11):
                    v = tuple(w[i:i + L])
                    if len(v) == L and None not in v and fin.get(v, 0) <= i: u[v] = u.get(v, 0) + 1; fin[v] = i + L
        v = max(u, key=lambda v: (nota(u[v], v), v)); P.append(corre(v)); N2 = []
        for w in H:
            i = 0; z = []
            while i < len(w):
                if tuple(w[i:i + len(v)]) == v: z.append(None); i += len(v)
                else: z.append(w[i]); i += 1
            N2.append(z)
        H = N2
    return P
notas = {'usos': lambda u, v: u, 'novedad': lambda u, v: d[corre(v)], 'usos*(largo-1)': lambda u, v: u * (len(v) - 1), 'usos*(novedad-1)': lambda u, v: u * (d[corre(v)] - 1)}
if 'elegir' in sys.argv:
  for rodeo in (0, 1):
    M = {k: [] for k in ['nada', 'las 2 ocultas', *notas]}
    for t in range(12):
        oc = r.sample(por[8], 2); tr = [palabra(x) for x in oc]; rod = (0,) * 7 + (1, 1)   # el rodeo no hace nada: 7 giros y 2 cambios
        def meta(sucio):
            w = ()
            for _ in range(3):
                w += r.choice(tr) if r.random() < .6 else tuple(r.choice((0, 1)) for _ in range(3))
                if sucio and rodeo and r.random() < .8: w += rod
            return w
        H = [meta(True) for _ in range(20)]; Q = [f for f in (corre(meta(False)) for _ in range(40)) if d[f]]
        for k in M:
            P = [] if k == 'nada' else oc if k == 'las 2 ocultas' else elige(H, notas[k]); dp = e.bola(G + P, n); M[k].append(np.mean([np.log2(W(b + len(P), dp[f])) for f in Q]))
    a = 'usos*(novedad-1)'; print('rodeos inutiles en las historias:', rodeo, '| log2 de cadenas escritas (menos es mejor)', {k: round(float(np.mean(v)), 2) for k, v in M.items()}, '| gana (empata) a largo en', sum(x < y - 1e-9 for x, y in zip(M[a], M['usos*(largo-1)'])), sum(abs(x - y) < 1e-9 for x, y in zip(M[a], M['usos*(largo-1)'])), 'de 12; a nada', sum(x < y for x, y in zip(M[a], M['nada'])), flush=True)

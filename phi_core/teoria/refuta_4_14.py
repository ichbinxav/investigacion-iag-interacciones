"""Refutador 4, resultado 14. a: T1 exacta en mundos ocultos al azar (programa propio). b ruido: rivales con el MISMO gasto que el censo.
 Rivales: (1) cumpleanos clasico: 2m pasados distintos vividos una vez, parejas/coincidencias; (2) Chao1 sobre lo mismo; (3) con ruido: agrupar vidas gemelas por votos de simbolo (distancia de Hamming)."""
import sys, os, importlib.util, itertools as it
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('c14', os.path.join(AQ, '14_censo.py')); c = importlib.util.module_from_spec(s); s.loader.exec_module(c); modo = sys.argv[1]; r = np.random.default_rng(414)
if modo == 'a':
    mal = 0; peor = 0; simple = 0
    for _ in range(20000):
        n = int(r.integers(1, 6)); O = int(r.integers(2, 4)); k = int(r.integers(1, 4)); al = r.choice([.05, .3, 1.]); T = r.dirichlet(np.full(n, al), n); B = r.dirichlet(np.full(O, al), n); m = int(r.integers(1, 8)); b = r.dirichlet(np.full(n, al), m); q = r.dirichlet(np.full(m, r.choice([.2, 1.])))
        F = []
        for y in it.product(range(O), repeat=k):
            v = np.ones(n)
            for o in y[::-1]: v = T @ (B[:, o] * v)
            F.append(b @ v)
        Pb = np.array(F).T; G = Pb @ Pb.T; R = q @ np.diag(G); Q = q @ (G ** 2) @ q; mal += R * R / Q > np.linalg.matrix_rank(Pb, 1e-12) + 1e-6 or R * R / Q > n + 1e-9; peor = max(peor, R * R / Q / n); simple += R / (q @ G @ q) > n + 1e-9
    print('20000 mundos ocultos: T1 violada', mal, '| censo/estados maximo %.4f' % peor, '| la version simple pasa de n en', simple)
if modo == 'b':
    e = float(sys.argv[2]); A = O = 3; t = k = 8; W = 100; med = np.median
    for m in (30, 60):
        for n in (3, 8, 20, 50, 200):
            L = []
            for i in range(W):
                M = c.Maq(n, A, O, e, r); w, Y, H = c.recoge(M, A, m, t, k, r); cl, ef = M.verdad(t, w); q = c.censo(Y, (3, 5, 8))[1]
                Z = [c.vive(M, tuple(int(x) for x in r.integers(0, A, t)), w)[1] for _ in range(2 * m)]; X = c.cuenta(Z); cum = 2 * m * (2 * m - 1) / 2 / max(X, .5); u = {z: Z.count(z) for z in set(Z)}; f1 = sum(v == 1 for v in u.values()); f2 = sum(v == 2 for v in u.values()); chao = len(u) + f1 * (f1 - 1) / 2 / (f2 + 1)
                # rival con ruido: grupos por cercania; umbral = lo que se separan las gemelas
                V = np.array(Z); d = (V[:, None] != V[None]).sum(2); g = []; 
                for a in range(len(V)):
                    for h in g:
                        if d[a, h].mean() <= max(1.5, 2 * k * e * 2 / 3 * 1.3): h.append(a); break
                    else: g.append([a])
                p = np.array([len(h) for h in g]) / len(V); N = len(V); agr = (N * (N - 1)) / max(1, sum(len(h) * (len(h) - 1) for h in g))
                L.append([ef] + [abs(np.log2(x / ef)) < 1 for x in (q, cum, chao, agr)] + [q, cum, agr])
            L = np.array(L); print(f'ruido {e} m={m} n={n:3d} efectivos {med(L[:,0]):5.1f} | a menos de x2: censo {L[:,1].mean():.2f} cumpleanos {L[:,2].mean():.2f} chao {L[:,3].mean():.2f} grupos {L[:,4].mean():.2f} | medianas censo {med(L[:,5]):.1f} cumple {med(L[:,6]):.1f} grupos {med(L[:,7]):.1f}', flush=True)

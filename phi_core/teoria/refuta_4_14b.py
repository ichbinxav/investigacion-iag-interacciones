"""Refutador 4, resultado 14: rival 'grupos' con los MISMOS datos del censo y sin decirle el ruido: junta vidas a menos de 1,5 veces la distancia media entre gemelas.
Segundo mundo ('parecidos'): pocas transiciones distintas y salida casi siempre igual, para que las clases se parezcan y el rival sufra."""
import sys, os, importlib.util
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('c14', os.path.join(AQ, '14_censo.py')); c = importlib.util.module_from_spec(s); s.loader.exec_module(c); r = np.random.default_rng(1414); med = np.median; modo = sys.argv[1]
for e in (0., .1):
    for m in (30, 60):
        for n in (1, 8, 50, 200):
            L = []
            for i in range(60):
                M = c.Maq(n, 3, 3, e, r)
                if modo == 'parecidos': M.o = (r.random(n) < .2).astype(int); M.O = 3
                w, Y, H = c.recoge(M, 3, m, 8, 8, r); ef = M.verdad(8, w)[1]; q = c.censo(Y, (3, 5, 8))[1]; V = np.array([v for y in Y for v in y]); a = np.repeat(np.arange(m), 2); d = (V[:, None] != V[None]).sum(2); um = 1.5 * np.mean([d[2 * j, 2 * j + 1] for j in range(m)]); g = []; et = np.zeros(2 * m, int)
                for j in range(2 * m):
                    for x, h in enumerate(g):
                        if d[j, h].mean() <= um: h.append(j); et[j] = x; break
                    else: et[j] = len(g); g.append([j])
                igual = (et[:, None] == et[None]) & (a[:, None] != a[None]); G = 2 * m * (2 * m - 2) / max(1, igual.sum()); L.append([ef, abs(np.log2(q / ef)) < 1, abs(np.log2(G / ef)) < 1, q, G, q > n * 1.0001, G > n * 1.0001])
            L = np.array(L); print(f'{modo} ruido {e} m={m} n={n:3d} efectivos {med(L[:,0]):5.1f} | a menos de x2: censo {L[:,1].mean():.2f} grupos {L[:,2].mean():.2f} | medianas {med(L[:,3]):.1f} {med(L[:,4]):.1f} | dice mas de n: {L[:,5].mean():.2f} {L[:,6].mean():.2f}', flush=True)

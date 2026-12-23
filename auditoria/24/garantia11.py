"""¿Se cumple la promesa del 95 % en la versión 1.1? Moneda, 700 casos, riesgo 5 %. Uso: garantia11.py desde hasta. Y comprueba que las reglas de dos rasgos no miran S."""
import sys, os, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(AQ + '/../../nucleo_comun'); sys.path[:0] = [R, AQ]
import nucleo as N, nucleo11 as M, pruebas as P
ad = P.Moneda(); a, b = map(int, sys.argv[1:3]); VR = M.raices(ad, range(10 ** 6, 10 ** 6 + 8000)); L = []; quien = {}
for s in range(a, b):
    W = M.Taller(ad, range(s * 1000, s * 1000 + 700), .05, s); c = W.elige(propuesta=(0, 1, 'tirar') if s % 2 else None); f = N.mide(ad, c[2], VR)[1].mean(); L.append(f); quien[c[1]] = quien.get(c[1], 0) + 1
    if s == a:
        C = W.cam['tirar']; I = np.arange(W.k); u = [p.d for p in M.dos_rasgos(C, 'tirar', I, [1, 3, 10, 30, 100, 300, 1000], .05)]
        C.F[W.k:] = np.random.default_rng(0).integers(0, 2, C.F[W.k:].shape); C.G[W.k:] *= 7; v = [p.d for p in M.dos_rasgos(C, 'tirar', I, [1, 3, 10, 30, 100, 300, 1000], .05)]; print('dos rasgos no mira fallos ni costes de S:', u == v, len(u))
print(f'{a}-{b}: incumplen {sum(x > .05 for x in L)} de {len(L)}; riesgo medio {np.mean(L):.4f}, máximo {max(L):.4f}', quien)

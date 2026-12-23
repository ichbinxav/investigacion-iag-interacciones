"""Enchufe: censo antes de modelar. censa() solo usa reset y step. Prueba: python 14_enchufe.py ruido m"""
import math, sys, os, importlib.util
import numpy as np
def censa(mundo, sorteo, m=60, t=8, cortes=(3, 5, 8)):
    "(suelo aproximado al 95 %, estimacion) del numero de estados. sorteo() da una entrada al azar. Gasta 2m(1+t+max(cortes)) observaciones"
    w = [sorteo() for _ in range(max(cortes))]; Y = []; sol = (1., 1.)
    for _ in range(m):
        p = [sorteo() for _ in range(t)]; v = []
        for _ in range(2):
            mundo.reset(); [mundo.step(u) for u in p]; v.append(tuple(mundo.step(u) for u in w))
        Y.append(v)
    for k in cortes:
        a = np.array([x[:k] == y[:k] for x, y in Y], float); q = np.array([[x[:k] == x2[:k] and y[:k] == y2[:k] for x2, y2 in Y] for x, y in Y], float); np.fill_diagonal(q, 0); g = q.sum(1)
        if g.sum() < 10: break                               # menos de 5 parejas: no se sabe
        n = a.mean() ** 2 * m * (m - 1) / g.sum()
        j = [2 * math.log(max(a.sum() - a[i], .5) / (m - 1)) - math.log(max(g.sum() - 2 * g[i], 1.) / ((m - 1) * (m - 2))) for i in range(m)]     # quitar un pasado cada vez
        sol = (max(1., n * math.exp(-1.645 * math.sqrt((m - 1) * np.var(j)))), max(1., n))
    return sol
# en PhiCore, tras piensa():  K = getattr(s.ley, 'K', None);  if K and s.memoria_mundo[0] > K: s.estado = 'le falta memoria'   (teorema 1: una maquina de K estados nunca pasa de K)
if __name__ == '__main__':
    s = importlib.util.spec_from_file_location('c14', os.path.join(os.path.dirname(os.path.abspath(__file__)), '14_censo.py')); c = importlib.util.module_from_spec(s); s.loader.exec_module(c); e, m = float(sys.argv[1]), int(sys.argv[2])
    for n in (1, 3, 8, 20, 50, 200):
        r = np.random.default_rng([16, n, m]); R = []
        for _ in range(100):
            M = c.Maq(n, 3, 3, e, r); w0 = []; so = lambda: (w0.append(int(r.integers(3))), w0[-1])[1]; a, b = censa(M, so, m); ef = M.verdad(8, w0[:8])[1]; R.append((a, b, ef, a > n, a > ef))
        R = np.array(R); print(f'ruido {e} m={m} n={n:3d}: suelo {np.median(R[:, 0]):.1f} estimado {np.median(R[:, 1]):.1f} efectivos {np.median(R[:, 2]):.1f} | suelo > estados: {R[:, 3].mean():.2f}, suelo > efectivos: {R[:, 4].mean():.2f}', flush=True)

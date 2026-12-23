"""Refutador 4, resultado 16: precio 'casillas usadas' cuando NO ha cambiado nada: arreglos falsos."""
import sys, os, math, importlib.util
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('r16', os.path.join(AQ, '16_reparar.py')); R = importlib.util.module_from_spec(s); s.loader.exec_module(R)
for m in (50, 100):
    F = []
    for i in range(100):
        r = np.random.default_rng([4160, m, i]); L, M = R.mundo(r, 1024, 0); X = R.entradas(r, m, 1024); Z = np.zeros((m, 7), np.int64); R.corre(M, X, Z); Y = Z[:, 6].copy(); f = r.random(m) < .1; Y[f] = (Y[f] + r.integers(1, 4, f.sum())) % 4; nu = len({(j, int(X[t, j + 1]), int(Z[t, j])) for t in range(m) for j in range(6)}); F.append([R.repara(L, X, Y, math.log(3 * q), True)[2] for q in (6 * m, nu)])
    print('sin cambio, m', m, 'arreglos falsos por mundo: rastro, solo usadas', np.mean(F, 0))

"peso efectivo de la otra ley en una mezcla 50/50 con 'nci' en una casilla sin ver. Uso: prueba_nci.py carpeta_maquina modulo"
import sys, importlib; sys.path.insert(0, sys.argv[1]); import numpy as np; N = importlib.import_module(sys.argv[2])
m = N.Maquina('nueva', 0); m.nuevo_mundo(); r = np.random.default_rng(0); X = np.zeros((4000, 13), int); X[:, :10] = r.integers(5, size=(4000, 10)); U = m.vals(X)
d = (('s', (0, 1)), (0, 0), (4, 1)); T = m._llena((0, 'nci', d), X[:0], np.zeros(0, int), U[:, :0]); J = np.arange(4000); a, b, c = (U[0] % 5, (U[4] + 1) % 5, (U[8] + 2) % 5); q = (c != a) & (c != b)
p = m.dist([(.5, 'nci', (*d, T)), (.5, 'cat', (8, 2))], X, U); print(sys.argv[2], 'casilla sin ver: peso efectivo de la otra ley %.3f (correcto 0,500)' % p[J, c][q].mean())

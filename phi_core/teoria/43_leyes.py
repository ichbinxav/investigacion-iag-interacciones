"""Inventor de leyes de juguete: funciones de 4 bits hechas con no, y, o, xor, ordenadas por tamano. m ideas por llamada, sin apuntar fallos.
Cuentas exactas (no hay sorteos). La creencia es 2^-tamano repartida entre las de ese tamano; los mundos pueden seguirla o no."""
import importlib.util, os, numpy as np
s = importlib.util.spec_from_file_location('c', os.path.join(os.path.dirname(os.path.abspath(__file__)), '43_comprueba.py')); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
X = [sum(((i >> j) & 1) << i for i in range(16)) for j in range(4)]; niv = {1: X}; visto = dict.fromkeys(X, 1)
for t in range(2, 7):
    nue = set(65535 ^ a for a in niv[t-1])
    for a in range(1, t-1):
        for f in niv[a]:
            for g in niv[t-1-a]: nue |= {f & g, f | g, f ^ g}
    niv[t] = [f for f in sorted(nue) if f not in visto]; visto.update(dict.fromkeys(niv[t], t))
tam = np.array(sorted(visto.values())); N = len(tam); n = np.bincount(tam); print('leyes distintas', N, 'por tamano', n[1:])
p = 2.**-tam/n[tam]; p /= p.sum(); m = 100
for nom, w in (('siguen la creencia', p), ('todas iguales', np.full(N, 1/N)), ('solo del tamano mayor', (tam == tam.max())/n[-1])):
    for R in (1, 2, 5, 20):
        pa = np.arange(N) < min(N, R*m); f = lambda e: w@(1-(1-e)**R)
        mz = f(np.minimum(1, .5*c.reparto(p, m, R)+.5*m/N))
        print('%-22s llamadas %2d | fija %.3f | dado uniforme %.3f | dado T1 %.3f | mitad y mitad %.3f | apuntando fallos %.3f' % (nom, R, w[:m].sum(), f(np.full(N, m/N)), f(c.reparto(p, m, R)), mz, w[pa].sum()))

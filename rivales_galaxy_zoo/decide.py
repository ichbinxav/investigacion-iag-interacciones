"""Interfaz de los rivales de Galaxy Zoo. decide(rival, a, b, c) -> ('pedir', None) o ('parar', respuesta).
a, b, c son los votos vistos hasta ahora de cada respuesta. Rivales: fijo, ventaja, beta, posterior, optima, dos_senales."""
import os, numpy as np
_z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tablas.npz')); TM = int(_z['TM']); _c = {}
def _tabla(rival, t):
    if (rival, t) not in _c: _c[rival, t] = np.unpackbits(_z[f'{rival}|{t}'])[:(TM + 1) ** 2].reshape(TM + 1, TM + 1).astype(bool)
    return _c[rival, t]
def decide(rival, a, b, c):
    t = a + b + c
    if t < 1: return ('pedir', None)
    if t > TM or _tabla(rival, t)[a, b]: return ('parar', int(np.argmax([a, b, c])))
    return ('pedir', None)

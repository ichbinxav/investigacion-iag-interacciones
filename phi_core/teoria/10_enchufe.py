"""Pieza para el nucleo: decidir que cambios propios quedarse probandolos MEZCLADOS y volviendo a mezclar los que suben."""
import numpy as np, math
class Criba:
    """n cambios candidatos; previo de cada uno N(-d, sig^2); una prueba de una mezcla lleva ruido s. K = cambios por prueba."""
    def __init__(c, n, m, d, sig=1., s=1., K=30, fresca=.35, semilla=0):
        c.n, c.d, c.sig, c.s, c.K, c.f = n, d, sig, s, K, fresca; c.r = np.random.default_rng([10, semilla]); c.M = np.full(n, -float(d)); c.V = np.zeros((n, m)); c.i = c.nuevo = 0
    def elige(c):
        "indices de la mezcla que toca probar: 65% de los que han subido y aun no convencen, 35% sin estrenar"
        q = int(round((1 - c.f) * c.K)); v = np.arange(c.nuevo); M = c.M[:c.nuevo]; v = v[(M > -c.d * 1.0001) & (M < c.d)]
        v = c.r.permutation(v[np.argsort(-c.M[v])][:3 * q])[:q]; h = min(c.n, c.nuevo + c.K - len(v)); S = np.r_[v, np.arange(c.nuevo, h)].astype(int); c.nuevo = h; return S
    def anota(c, S, y):
        "y = lo que ha mejorado la maquina con TODOS los cambios S puestos (actualizacion gaussiana exacta)"
        V = c.V[:, :c.i]; f = -V @ V[S].sum(0); f[S] += c.sig ** 2; q = f[S].sum() + c.s ** 2; c.M += f * (y - c.M[S].sum()) / q; c.V[:, c.i] = f / math.sqrt(q); c.i += 1
    def queda(c): return np.flatnonzero(c.M > 0)
# En el nucleo, entre universo y universo (los cambios son piezas de memoria, mandos o lenguajes que se pueden poner y quitar):
#   S = criba.elige(); y = nota(maquina.con(S), u) - nota(maquina, u); criba.anota(S, y); al acabar: maquina = maquina.con(criba.queda())
#   nota = log-prob media en los episodios de comprobacion de un universo de entrenamiento, nunca del examen.

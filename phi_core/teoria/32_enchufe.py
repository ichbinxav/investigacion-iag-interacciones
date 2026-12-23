"""Pieza para el nucleo: elegir la prueba por metas propias. Uso: PhiCore._prueba = prueba_metas (comprobada solo con maquinas de juguete)."""
import numpy as np
def prueba_metas(s, tau=.05, N=24):
    if not s.op['elige'] or len(s.C) < 2 or s.r.random() < .25: return s._u()          # la parte al azar se queda: ver teorema 5
    U = [s._u() for _ in range(N)]; w = np.array([c[0] for c in s.C[:5]]); w = w / w.sum(); nota = np.zeros(N)
    for j, t in enumerate(s.forma['salida']):
        V = np.array([[c[1].predice(z, u)[j] for u in U] for c, z in zip(s.C[:5], s.zs)], float)
        if t != 'entero': V = np.round(V / (.5 * s.esc[j]))                             # en real, resultado = casilla de media desviacion
        for v in np.unique(V):                                                         # cada valor que alguna ley promete es una meta
            q = w @ (V == v)
            if q.max() < 1 - tau: nota += q * (1 - q)                                  # sin plan comun: meta abierta
    s.aburrida = bool(nota.max() < tau)                                                # nada que proponerse: pedir leyes nuevas o parar
    return s._u() if s.aburrida else U[int(np.argmax(nota))]

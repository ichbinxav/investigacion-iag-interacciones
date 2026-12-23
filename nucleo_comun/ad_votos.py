"""Revisión humana: ¿cuántos votos hay que pedir para saber qué elige el panel?"""
import numpy as np
from nucleo import Adaptador

def prepara(csv, salida):                          # una vez: del CSV original a una lista de votos por imagen, en orden de participante
    d = np.loadtxt(csv, delimiter=',', skiprows=1, usecols=(0, 2, 6, 8), dtype=int); d = d[d[:, 1] == 0]
    d = d[np.lexsort((d[:, 0], d[:, 3]))]; np.savez_compressed(salida, voto=d[:, 2].astype('int8'), n=np.bincount(d[:, 3], minlength=10000))

class Votos(Adaptador):
    nombre = 'revisión humana'
    def __init__(s, ruta):
        z = np.load(ruta); s.v = np.split(z['voto'], np.cumsum(z['n'])[:-1])
        s.gana = [np.flatnonzero((c := np.bincount(v, minlength=10)) == c.max()) for v in s.v]
    def inicio(s, caso): return caso, 0, (0,) * 10
    def acciones(s, e): return [('voto', 1.0)] if e[1] < len(s.v[e[0]]) else []
    def aplica(s, e, a): k = s.v[e[0]][e[1]]; return e[0], e[1] + 1, e[2][:k] + (e[2][k] + 1,) + e[2][k + 1:]
    def rasgos(s, e): o = sorted(e[2], reverse=True); return o[0] - o[1], o[1], o[2], sum(x > 0 for x in o), e[2].index(o[0])
    def fallo(s, e): return float(e[2].index(max(e[2])) not in s.gana[e[0]])

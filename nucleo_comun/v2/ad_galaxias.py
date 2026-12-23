"""Votos de Galaxy Zoo. Es el adaptador de votos de la versión 1 (ad_votos.py), con tres respuestas en vez de diez y los datos nuevos. Mismos rasgos, sin variantes probadas."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gz
from nucleo2 import Adaptador

class Galaxias(Adaptador):
    nombre = 'votos de Galaxy Zoo'
    def __init__(s, ruta):
        s.ids, c = gz.carga(ruta); s.v = [gz.orden(i, r) for i, r in zip(s.ids, c)]; s.gana = [gz.correctas(r) for r in c]
    def inicio(s, caso): return caso, 0, (0,) * 3
    def acciones(s, e): return [('voto', 1.0)] if e[1] < len(s.v[e[0]]) else []
    def aplica(s, e, a): k = s.v[e[0]][e[1]]; return e[0], e[1] + 1, e[2][:k] + (e[2][k] + 1,) + e[2][k + 1:]
    def rasgos(s, e): o = sorted(e[2], reverse=True); return o[0] - o[1], o[1], o[2], sum(x > 0 for x in o), e[2].index(o[0])
    def fallo(s, e): return float(e[2].index(max(e[2])) not in s.gana[e[0]])

"""Adaptador del núcleo: ¿cuántas respuestas hay que terminar para saber cuál gana la votación?"""
from nucleo import Adaptador

class Cadenas(Adaptador):
    nombre = 'votación entre respuestas de un modelo'
    def __init__(s, votos, tokens): s.v, s.t, s.N = votos, tokens, votos.shape[1]
    def inicio(s, c): return c, 0, ()
    def _cab(s, e): o = sorted((e[2].count(x) for x in set(e[2])), reverse=True) + [0, 0]; return o[0], o[1]
    def acciones(s, e):                             # sin acciones cuando el resultado ya no puede cambiar
        a, b = s._cab(e); return [] if a - b > s.N - e[1] or e[1] == s.N else [('respuesta', float(s.t[e[0]][e[1]]))]
    def aplica(s, e, a): return e[0], e[1] + 1, e[2] + (int(s.v[e[0]][e[1]]),)
    def rasgos(s, e): a, b = s._cab(e); return a - b, b
    def fallo(s, e):
        w = [int(x) for x in s.v[e[0]]]; c = {x: w.count(x) for x in w}
        return 1.0 if not e[2] else float(c[max(sorted(set(e[2])), key=e[2].count)] < max(c.values()))

"""Adaptador al núcleo congelado: un caso = una zona en un minuto. caso = (intervalo garantizado, orden anterior, T real)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.dont_write_bytecode = True
import nucleo
from prueba import L, H
orden = lambda x, u: 1 if x < L else 0 if x > H else u
class Clima(nucleo.Adaptador):
    nombre = 'clima'; exacto = True
    def inicio(s, c): return c + (False,)
    def acciones(s, e): return [] if e[4] else [('leer', 1.0)]
    def aplica(s, e, a): return (e[3], e[3], e[2], e[3], True)
    def rasgos(s, e): return (H - e[1] if e[2] else e[0] - L,)      # margen hasta el umbral que importa
    def puede_parar(s, e): return e[4] or orden(e[0], e[2]) == orden(e[1], e[2])
    def fallo(s, e): return float(orden(e[3], e[2]) not in (orden(e[0], e[2]),))
POL = nucleo.Politica(tipo='regla', rasgo=0, signo=1, umbral=-1e9)      # parar en cuanto el certificado lo permite
AD = Clima()

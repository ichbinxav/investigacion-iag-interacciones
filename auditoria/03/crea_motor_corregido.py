"""Copia corregida de motor.py; no toca el original. Uso: crea_motor_corregido.py motor.py salida.py
En 'nci' (tabla nueva de dos valores que decide entre dos leyes) una casilla sin ver daba 0,2 a cada ley y 0,6 a valores que no existen:
al mezclarla con otras hipotesis pesaba 0,4 en vez de 1. Ahora da 0,5 y 0,5."""
import sys
t = open(sys.argv[1]).read(); a = "L = np.zeros((K,) * ar + (K,)); g = s._args(d[0], X, U)"
assert t.count(a) == 1, 'motor.py ha cambiado'
open(sys.argv[2], 'w').write(t.replace(a, "L = np.zeros((K,) * ar + (K,)); L[..., 2:] = -30. if h[1] == 'nci' else 0.; g = s._args(d[0], X, U)"))

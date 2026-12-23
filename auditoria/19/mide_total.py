"""Riesgo total por union de la ruta 56/K1 -> 78/K -> m3/K15 (max sobre s de la suma exacta)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cota_conjunta import *
f = niveles_conjunto
b1 = [riesgo(56, s, 1, f) for s in range(16)]; b2 = [riesgo(78, s, 10, f) for s in range(16)]
print('56/K1+78/K10+LVIII(100)', float(max(x + y for x, y in zip(b1, b2))) + 0.0005837210473869967)
for m in (91, 92, 93):
    b3 = [riesgo(m, s, 15, f) for s in range(16)]
    print(m, 'ruta nueva total', float(max(map(sum, zip(b1, b2, b3)))), flush=True)
o1 = [riesgo(56, s, 1, niveles_original) + riesgo(78, s, 9, niveles_original) for s in range(16)]
for m in (95, 96): print(m, 'misma idea con cota original', float(max(a + riesgo(m, s, 15, niveles_original) for s, a in enumerate(o1))), flush=True)

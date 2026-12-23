import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mundos_practica as W, examinador as X; from motor import Maquina
v = int(sys.argv[1]); modo = sys.argv[2]; n = int(sys.argv[3]); _, L = W.vida(v, 5)
C = W.cerca(v, L, n) if len(sys.argv) < 5 else W.sexto(v, L, sys.argv[4], n)
for k, w in enumerate(C):
    m = Maquina(modo, v); 
    if modo == 'referencia': m.toma(L)
    t = time.time(); r = X.mundo(m, w['mundo'], (v, k)); print(k, w['mundo'].eps, round(r['coste']), [round(x, 2) for x in r['notas']], round(r['seg'], 1), [(t_, h[0][1], round(h[0][0], 2)) for t_, h in m.H.items() if t_[0] in w['acciones_ajenas']], f'e={m.e:.2f}', flush=True)

"""Cada papel, con la Referencia (biblioteca verdadera) y con la Nueva. Uso: roles.py vida papel[,papel] [maquinas]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import numpy as np, mundos_practica as W, examinador as X, motor as N
v=int(sys.argv[1]); _,L,vi=W.vida(v,0)
for q in sys.argv[2].split(','):
    r=np.random.default_rng([55,v]); C=W.sexto(v,L,q,3) if q in W.SEXTO else W.cerca(v,L,vi,3) if q=='cerca' else [W.mundo_con(r,lambda r:W.PAPELES[q](L[int(r.integers(6))],r),q) for _ in range(3)]
    for k,w in enumerate(C):
        for mo in (sys.argv[3].split(',') if len(sys.argv)>3 else ('referencia','nueva')):
            m=N.Maquina(mo,3); m.toma(L) if mo=='referencia' else 0; r_=X.mundo(m,w,(v,k)); print(f"{q:7s}{k} {w['mundo'].eps:4} {mo[:6]} {r_['coste']:4.0f} aj {r_['coste_ajeno']:4.0f} {r_['notas'][-1]:.2f} {r_['seg']:4.1f}s",[(h[0][1],round(h[0][0],2)) for t_,h in m.H.items() if t_[0] in w['acciones_ajenas'] and h[0][1]!='cat'],r_['error'][-80:],flush=True)

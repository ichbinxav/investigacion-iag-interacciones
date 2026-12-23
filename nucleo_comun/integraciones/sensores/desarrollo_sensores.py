"""Elecciones de diseño, SOLO con el primer tercio de cada serie: se aprende con el principio y se prueba con lo que sigue (dos cortes)."""
import sys, time, json, numpy as np
import examen as X, ad_sensores as A
from sklearn.linear_model import LogisticRegression
MITAD = A.N.Politica(tipo='regla', rasgo=0, signo=0, umbral=1, accion='mitad')
orig = A.Sensores.hist
def cols(c): return lambda s, z, i: orig(s, z, i)[:, c]
B=[0,1,2,3,4,5,6]
V = {'todo': (3, None), 'C.3':(.3,None), 'C1':(1,None), 'C10': (10, None), 'un_periodo': (3, B+[7,8,9]), 'sin_media': (3, B+[7,8,10,11]), 'sin_periodo': (3, B), 'solo_media':(3,B+[9,12])}
tot = {}
for serie in X.SERIES:
    b, t = X.bits(serie); b = b[:t]; r = {}
    for v, (C, c) in V.items():
        A.Sensores.hist = orig if c is None else cols(c); A.LogisticRegression = lambda C_=C, **k: LogisticRegression(C=C, max_iter=2000); r[v] = []
        A.LogisticRegression = (lambda CC: (lambda C, max_iter: LogisticRegression(C=CC, max_iter=max_iter)))(C)
        for f, g in ((.5, .75), (.75, 1)):
            r[v].append(X.prueba(b[:int(g * t)], int(f * t), MITAD)[0])
        tot[v] = tot.get(v, 0) + sum(r[v])
    print(serie, r, flush=True)
print(tot)

"""Una lectura binaria que se equivoca con probabilidad p en cada repeticion (fallo al azar, no adversario con tope).
Regla del teorema con un canal: parar al reunir f+1 iguales. Rival: parar cuando un valor lleva ventaja d. Calculo exacto (programacion dinamica)."""
from math import inf
def primero(f,p):
    V={(0,0):1.}; e=n=0.
    while V:
        W={}
        for (a,b),w in V.items():
            n+=w
            for A,B,x in((a+1,b,1-p),(a,b+1,p)):
                if A==f+1: continue
                if B==f+1: e+=w*x; continue
                W[A,B]=W.get((A,B),0)+w*x
        V=W
    return e,n
def ventaja(d,p):
    r=(1-p)/p; e=1/(1+r**d); return e,d*(1-2*e)/(1-2*p)
for p in(.05,.1,.2,.3):
    for meta in(1e-2,1e-3,1e-4):
        f=next(f for f in range(400) if primero(f,p)[0]<=meta); d=next(d for d in range(1,99) if ventaja(d,p)[0]<=meta); a,b=primero(f,p),ventaja(d,p)
        print(f'p={p} error<={meta:g}: f+1={f+1} iguales {a[1]:.2f} lecturas (error {a[0]:.1e}) | ventaja {d}: {b[1]:.2f} (error {b[0]:.1e}) | {100*(b[1]/a[1]-1):+.0f} %')

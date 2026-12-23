# Comprobaciones pequeñas del informe. Todo exacto salvo el programa lineal.
import json,itertools
from fractions import Fraction as F
from functools import lru_cache
from math import comb
import numpy as np
from scipy.optimize import linprog
out=open('comprueba.txt','w')
def p(*a):
    print(*a); print(*a,file=out,flush=True)
# 1. XLIV: brecha U/L-1 con la cota inferior antigua y la nueva (128 posiciones, d=f+1>=3)
j=json.load(open('../ventanas_certificado/juego_k7_g1.json'))
N,De=F(j['N']),F(j['D'])
A7=16*N/(16*De-1)            # 16 bloques de 7 y 16 separadores: suma(k+1)=128=n, un separador de mas en la formula de bloque128
p('A para n=127, no se usa:',float(A7))
for nombre,A in (('XLIV',F(2055,5301)),('n=127 (no se usa)',A7),('impreso 0,42084',F(42084,100000))):
    g=lambda d:(1+F(9,8*d))/(1+A/d)-1
    d=next(d for d in range(3,99) if g(d)<=F(5,100))
    p('brecha<=5%:',nombre,'primer f',d-1,'brecha',round(100*float(g(d)),4),'| f=13:',round(100*float(g(14)),4),'| f=12:',round(100*float(g(13)),4))
p('A minima para f=13:',float((F(9,8)-F(5,100)*14)/F(105,100)))
p('sobrecoste sobre certificado <=5% desde f =',next(d for d in range(3,99) if F(9,8*d)<=F(5,100))-1)
# 2. Azar en los bordes, k=1: valor exacto del juego por programa lineal sobre politicas deterministas (n pequeno)
def valor(n,w):
    X=list(itertools.product((0,1),repeat=n)); V=[range(i,i+w) for i in range(n-w+1)]
    dec=lambda e:all(any(e[i]==1 for i in v) or all(e[i]==0 for i in v) for v in V)
    def C(x): return min(sum(m) for m in itertools.product((0,1),repeat=n) if dec([x[i] if m[i] else None for i in range(n)]))
    cert={x:C(x) for x in X}
    # forma secuencial: variable = prob. de realizacion de (estado de lecturas, siguiente posicion), con historial como estado (memoria perfecta por conjunto leido y valores)
    # el orden pasado no cambia lo que falta: basta flujo sobre estados e
    est={};
    def visita(e):
        if e in est: return
        est[e]=len(est)
        if not dec(e):
            for i in range(n):
                if e[i] is None:
                    for b in (0,1): visita(e[:i]+(b,)+e[i+1:])
    raiz=(None,)*n; visita(raiz)
    var={}; 
    for e in est:
        if not dec(e):
            for i in range(n):
                if e[i] is None: var[e,i]=len(var)
    T=len(var); Aeq=np.zeros((len(est),T+1)); beq=np.zeros(len(est)); filas=[]
    for e,k in est.items():
        if dec(e): continue
        for i in range(n):
            if e[i] is None: Aeq[k,var[e,i]]+=1
            else:
                q=e[:i]+(None,)+e[i+1:]
                if (q,i) in var: Aeq[k,var[q,i]]-=1
        if e==raiz: beq[k]=1
        filas.append(k)
    Aub=np.zeros((len(X),T+1)); bub=np.array([cert[x] for x in X],float)
    for r,x in enumerate(X):
        for (e,i),v in var.items():
            if all(a is None or a==b for a,b in zip(e,x)): Aub[r,v]=1
        Aub[r,T]=-1
    c=np.zeros(T+1); c[T]=1
    s=linprog(c,A_ub=Aub,b_ub=bub,A_eq=Aeq[filas],b_eq=beq[filas],bounds=[(0,None)]*(T+1),method='highs')
    return s.fun
for n,w in ((2,2),(3,2),(4,2),(5,2),(3,3),(4,3),(5,3)):
    G=(w-1)*((n+1)//(w+1)); v=valor(n,w)
    p('borde k=1 n',n,'w',w,'G',G,'cota G/2',G/2,'valor con azar',round(v,6),F(v).limit_denominator(60)); assert v>=G/2-1e-9 and v<=G+1e-9
# 3. LV: cotas de una tanda
B=lambda m,t:F(sum(comb(m,j) for j in range(t+5)),2**m)
p('B(24,0)',float(B(24,0)),'B(27,1)',float(B(27,1)))

# Refutador de 38: familia propia contra la conjetura "peor tamano <= K+s+2r", y ataque a la cota r(K+s)
# h: una letra de entrada, s=1, cada celda c -> c+1 mod L, y anade 0. Imagen: bajadas ciclicas acabadas en 0.
import os, importlib.util, random, itertools as I
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'38_peldano.py'); s_=importlib.util.spec_from_file_location('d',p); d=importlib.util.module_from_spec(s_)
import sys; sys.argv=['x','nada']; s_.loader.exec_module(d)
for L in range(2,8):
    h=([0],[[0]*L],[[(c+1)%L for c in range(L)]],[0])
    D=([{c:c+1 for c in range(L)}]+[{(v-1)%L:(v-1)%L+1} for v in range(L)],{0,1})   # estado v+1: ultima letra v; acepta vacia y acabar en 0
    assert d.exacta(h,D); r=L+1
    for e in range(1,r+0):   # minimo: ningun par de estados equivalente (comprobado por Moore)
        pass
    P=[[0 if q in D[1] else 1 for q in range(r)]]
    while 1:
        f=[(P[-1][q],tuple(P[-1][D[0][q][c]] if c in D[0][q] else -1 for c in range(L))) for q in range(r)]; o=sorted(set(f)); f=[o.index(v) for v in f]
        if len(set(f))==len(set(P[-1])): break
        P.append(f)
    rmin=len(set(P[-1]))
    for K in (2,3,4,6):
        # mundo: cuenta ceros leidos con K estados; en el K-esimo escribe mal
        nx=[[min(q+1,K-1) if c==0 else q for c in range(L)] for q in range(K)]; la=[[(c+1)%L for c in range(L)] for _ in range(K)]; la[K-1][0]=0
        W=([0],nx,la,[0]*K); a=b=(); t=0
        while a==b and t<400: a=d.paso(h,0,a); b=d.paso(W,0,b); t+=1
        print('L',L,'r',r,'minimo',rmin,'K',K,'primer desacuerdo',t,'cota',r*(K+1),'conjetura',K+1+2*r,'ROTA' if t>K+1+2*r else '')

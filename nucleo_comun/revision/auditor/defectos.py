import sys,os,random; sys.dont_write_bytecode=True
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,B); os.chdir(B)
import numpy as np, nucleo as N
from scipy.stats import beta
print('== cota: desbordamiento por abajo de (1-p)^n')
for k,n,d in ((0,2000,.05),(45,2185,.0167),(20,40000,.05),(790,40000,.05),(990,10000,.05),(1950,10000,.05),(740,4000,.05),(1000,5000,.05)):
    print(k,n,'cota',round(N.cota(k,n,d),6),'exacta',round(beta.ppf(1-d,k+1,n-k),6),'puntual',k/n)
print('== exacto=True: puede_parar cierto y acciones no vacías, como dice el contrato')
class Mayoria(N.Adaptador):
    exacto=True; T=15
    def __init__(s,vacia): s.vacia=vacia
    def v(s,c): r=random.Random(c); p=.5+.4*(r.random()<.5); return [int(r.random()<p) for _ in range(s.T)]
    def inicio(s,c): return c,0,0
    def seguro(s,e): return max(e[2],e[1]-e[2])>s.T//2
    def acciones(s,e): return [] if e[1]>=s.T or (s.vacia and s.seguro(e)) else [('voto',1.0)]
    def aplica(s,e,a): return e[0],e[1]+1,e[2]+s.v(e[0])[e[1]]
    def rasgos(s,e): return e[1],e[2]
    def puede_parar(s,e): return s.seguro(e)
    def fallo(s,e): return float((e[2]>e[1]-e[2])!=(sum(s.v(e[0]))>s.T/2))
for vacia in (False,True):
    ad=Mayoria(vacia); p=N.aprende(ad,range(600),0.0); R=[N.Nodo(ad,ad.inicio(c),0,0.) for c in range(9000,9500)]; g,f,_=N.mide(ad,p,R)
    print('acciones [] al estar seguro' if vacia else 'solo puede_parar','-> coste',g.mean(),'fallos',f.mean(),p.d['tipo'])
    if not vacia:
        m=[]
        for r in R:
            n=r
            while not n.para: n=n.hijo(ad,'voto')
            m.append(n.g)
        print('   coste si se parase en cuanto puede_parar es cierto:',np.mean(m))
print('== caso inicial sin acciones, con y sin unidades')
class SinAcc(N.Adaptador):
    def __init__(s,uni): s.uni=uni
    def inicio(s,c): return c,0,0
    def T(s,c): return 0 if c%5==0 else 12
    def tira(s,c,i): return 1 if random.Random(c*100+i).random()<(.8 if random.Random(c).random()<.5 else .2) else -1
    def acciones(s,e): return [('tirar',1.0)] if e[1]<s.T(e[0]) else []
    def aplica(s,e,a): return e[0],e[1]+1,e[2]+s.tira(e[0],e[1])
    def rasgos(s,e): return abs(e[2]),e[2]
    def unidades(s,e): return e[1] if s.uni else 0
    def fallo(s,e): return float((e[2]>0)!=(sum(s.tira(e[0],i) for i in range(s.T(e[0])))>0))
for uni in (0,1):
    ad=SinAcc(uni)
    try:
        p=N.aprende(ad,range(1500),.05); print('unidades',uni,'sin error',p.d['tipo'])
        ap=N.Aprendiz(ad,list(range(800)),0); r=[x for x in ap.raices if not x.acc]; C=ap.corte+sum(t[0]<0 for t in ap.arb[1])
        print('  raíces sin acciones',len(r),'celda guardada distinta de la actual',sum(x.c!=(0 if x.para else ap.corte)+N.celda(ap.arb[0],x.x) for x in r),'fuera de rango',sum(x.c>=C for x in r))
    except Exception as e: print('unidades',uni,'ERROR',type(e).__name__,e)

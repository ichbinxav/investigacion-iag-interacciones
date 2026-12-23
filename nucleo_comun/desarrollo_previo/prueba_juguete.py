# El núcleo contra un problema cuyo óptimo se calcula exacto: moneda con sesgo .8 hacia 0 o 1; pedir tiradas (coste 1) y parar acertando el lado.
import sys,time,random; sys.path.insert(0,'.'); import numpy as np, nucleo as N
P,T=.8,25
class Moneda(N.Adaptador):
    nombre='moneda'
    def inicio(s,c): return (c,0,0)
    def acciones(s,e): return [('tirar',1.0)] if e[1]<T else []
    def aplica(s,e,a): return (e[0],e[1]+1,e[2]+(1 if random.Random(e[0]*100+e[1]).random()<P else -1)*(1 if e[0]%2 else -1))
    def rasgos(s,e): return (abs(e[2]),e[1],e[2])
    def fallo(s,e): return float((e[2]>0)!=(e[0]%2==1)) if e[2] else .5 if False else float((e[2]>0)!=(e[0]%2==1))
def optimo(lam):
    # valor exacto con horizonte T: estado = (tiradas, diferencia a favor de 1), a priori 1/2
    V={}
    for t in range(T,-1,-1):
        for d in range(-t,t+1,2):
            w=P**d; z=(1-P)**d; post=w/(w+z) if abs(d)<200 else float(d>0); err=1-post if d>0 else post
            q=lam*err
            if t<T: p1=post*P+(1-post)*(1-P); q=min(q,1+p1*V[t+1,d+1]+(1-p1)*V[t+1,d-1])
            V[t,d]=q
    return V[0,0]
ad=Moneda(); t0=time.time(); ap=N.Aprendiz(ad,range(2000),0); print('aprende',round(time.time()-t0,1),'s celdas',ap.corte)
prueba=[N.Nodo(ad,ad.inicio(c),0,0.0) for c in range(100000,108000)]
for lam,_,q in ap.q[8:24:3]:
    g,f,_=N.mide(ad,ap.tabla(q),prueba); print(f'precio del fallo {lam:9.1f}  núcleo {g.mean()+lam*f.mean():7.3f}  óptimo exacto {optimo(lam):7.3f}  (coste {g.mean():.2f}, fallos {f.mean():.4f}, ±{1.96*(g+lam*f).std()/len(g)**.5:.3f})')

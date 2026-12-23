"""Comprobacion propia, sin mirar los programas de los revisores.
1) Q30: Gauss modulo 2 en las mismas 100 instancias. 2) Q22: coste sin memoria. 3) Elegir entre seno, cubica y racional cuando la ley verdadera no esta en la lista."""
import numpy as np, json, time
# 1) mismas instancias que iag_q30.py
rng=np.random.default_rng(30)
def inst(c):
    o=[]
    for _ in range(c):
        A=np.zeros((48,24),dtype=np.int16)
        for f in A: f[rng.choice(24,3,replace=False)]=1
        b=A@rng.integers(0,2,24)%2; o.append((A,b,rng.integers(0,2,24)))
    return o
inst(20); prueba=inst(100)
def gauss(A,b):
    M=np.c_[A,b].astype(np.uint8); r=0; piv=[]
    for j in range(A.shape[1]):
        p=np.flatnonzero(M[r:,j])
        if not len(p): continue
        p=p[0]+r; M[[r,p]]=M[[p,r]]; k=M[:,j].astype(bool); k[r]=False; M[k]^=M[r]; piv.append(j); r+=1
    if M[r:,-1].any(): return None
    x=np.zeros(A.shape[1],int); x[piv]=M[:r,-1]; return x
t=time.process_time(); ok=sum(x is not None and not ((A@x-b)%2).any() for A,b,_ in prueba for x in [gauss(A,b)])
print('1) Gauss resuelve',ok,'de 100 en',round((time.process_time()-t)*1000,1),'ms en total; la regla aprendida, 56')
# 2)
print('2) sin memoria 5000*65 =',5000*65,'; con memoria 131008 ->',round(100*(1-131008/325000),1),'% menos')
# 3) x' = a x + c f(x) + u + ruido; candidatas: seno, cubica, racional. Verdad: una de ellas o tanh(2x)
F={'seno':np.sin,'cubica':lambda x:x-x**3/6,'racional':lambda x:x/(1+x*x)}
V=dict(F,**{'FUERA tanh(2x)':lambda x:np.tanh(2*x),'FUERA |x|':np.abs,'FUERA x*cos(2x)':lambda x:x*np.cos(2*x)})
def corre(verdad,n,ruido,r):
    a,c=r.uniform(.2,.5),r.uniform(.3,.8); x=0.; X=[];U=[];Y=[]
    for _ in range(n):
        u=r.uniform(-1,1); y=a*x+c*V[verdad](x)+u+ruido*r.normal(); X.append(x);U.append(u);Y.append(y); x=y
    X,U,Y=map(np.array,(X,U,Y)); L=[]; S=[]
    for f in F.values():
        D=np.c_[X,f(X)]; w,*_=np.linalg.lstsq(D,Y-U,rcond=None); e=Y-U-D@w; s=e@e; S.append(s/(n-2)); L.append(-.5*s/ruido**2)          # ruido conocido
    L=np.array(L); p=np.exp(L-L.max()); p/=p.sum(); k=int(p.argmax()); return list(F)[k],p[k],(n-2)*S[k]/ruido**2
from scipy.stats import chi2
print('3) 400 mundos por fila, 80 experimentos, ruido 5 %. declara = peso > 0,95; aviso = el error no cuadra con el ruido conocido (1 %)')
for v in V:
    R=[corre(v,80,.05,np.random.default_rng([3,i])) for i in range(400)]; dec=[q for q in R if q[1]>.95]; lim=chi2.ppf(.99,78)
    print(f"   {v:16s} declara {len(dec)/4:5.1f} %  acierta al declarar {100*np.mean([q[0]==v for q in dec]) if dec else 0:5.1f} %  aviso {np.mean([q[2]>lim for q in R])*100:5.1f} %")

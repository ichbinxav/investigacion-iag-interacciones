# Escrito tras prueba.py. Exito: 0 incumplimientos en 1-3. 4 es solo una tabla de la formula.
import json,itertools
import numpy as np
from math import comb,log2
r=np.random.default_rng(7);o={}
# 1 varias clases: errores <= 2/gamma^2 y decodificacion identica donde el margen es exigible
mal=0;peor=0
for _ in range(300):
    K,d,N=r.integers(3,7),r.integers(2,15),r.integers(5,80);g=r.uniform(.05,.4)
    T=r.normal(size=(K,d));T/=np.linalg.norm(T);Q=r.normal(size=(N,d));Q/=np.linalg.norm(Q,axis=1)[:,None]
    S=Q@T.T;y=S.argmax(1);z=np.sort(S,1);ok=z[:,-1]-z[:,-2]>=g
    W=np.zeros((K,d));msg=[]
    for i,q in enumerate(Q):
        p=int((W@q).argmax())
        if ok[i] and p!=y[i]: msg.append((i,int(y[i])));W[y[i]]+=q;W[p]-=q
    m=dict(msg);W=np.zeros((K,d));sal=[]
    for i,q in enumerate(Q):
        p=int((W@q).argmax())
        if i in m: W[m[i]]+=q;W[p]-=q;p=m[i]
        sal.append(p)
    mal+=bool((np.array(sal)[ok]!=y[ok]).any() or len(msg)>2/g**2+1e-9);peor=max(peor,len(msg)*g*g/2)
o['multiclase']=dict(incumplimientos=mal,peor_uso_de_la_cota=float(peor))
# 2 subconjunto S con |S|<=lambda_min/gamma^2: las 2^k etiquetas salen con norma <=1
mal=n=0
for _ in range(200):
    k=int(r.integers(2,7));Q=r.normal(size=(k,12));Q/=np.linalg.norm(Q,axis=1)[:,None];G=Q@Q.T
    g=(np.linalg.eigvalsh(G)[0]/k)**.5
    for y in itertools.product((-1,1),repeat=k):
        w=g*Q.T@np.linalg.solve(G,np.array(y));n+=1
        mal+=np.linalg.norm(w)>1+1e-9 or (np.array(y)*(Q@w)<g-1e-9).any()
o['inferior_por_conjunto']=dict(etiquetas=n,incumplimientos=int(mal))
# 3 lecturas exactas, enumeracion: certificado minimo de unos leidos
mal=0
for d in (8,10):
    for gd in (2,4,6):
        V=[s for s in itertools.product((-1,1),repeat=d) if abs(sum(s))>=gd]
        for s in V[:40]:
            if sum(s)<0: continue
            best=min(len(T) for t in range(d+1) for T in itertools.combinations(range(d),t) if not any(sum(v)<0 and all(v[i]==s[i] for i in T) for v in V)) if d==8 else None
            if best is not None: mal+=best!=(d-gd)//2+1
o['lecturas_exactas_d8']=dict(incumplimientos=mal)
# 4
t=[]
for g in (.5,.2,.1,.05):
    for N in (1000,1000000):
        k=int(((1/g-1)/2)**2+1e-9);M=int(1/g**2+1e-9)
        t.append((g,N,round(log2(comb(N,k)),1),round(log2(sum(comb(N,i) for i in range(min(N,M)+1))),1)))
o['tabla']=t
json.dump(o,open('extra.json','w'),indent=1);print(json.dumps(o))

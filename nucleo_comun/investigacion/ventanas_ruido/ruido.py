import itertools, random, math, json, time
import numpy as np
from scipy.optimize import linprog
from juegos import certs, precios, derecha
t0=time.time(); random.seed(7); out=open('ruido.jsonl','w')
def esc(**k): out.write(json.dumps(k)+"\n"); out.flush(); print(k)
def frac(n,w,k,c,x):
    m=w-k+1; A=[]
    for s in range(n-w+1):
        V=range(s,s+w); g=[i for i in V if x>>i&1]; need=k
        if len(g)<k: g=[i for i in V if not x>>i&1]; need=m
        for a in itertools.combinations(g,len(g)-need+1): A.append([-(i in a) for i in range(n)])
    A=np.unique(np.array(A,float),axis=0)
    return linprog(c,A_ub=A,b_ub=-np.ones(len(A)),bounds=(0,None),method='highs').fun
# 1. certificado fraccionario: Y <= C* <= C ; precios <= max(k,m) C*
peor=0; mal=0; rel=0; N=0
for n,w,k in [(5,5,3),(6,4,2),(7,5,3),(8,5,3),(8,4,3)]:
    for rep in range(3):
        c=[random.randint(1,6) for _ in range(n)]; C=certs(n,w,k,c)
        for x in random.sample(range(1<<n),min(1<<n,60)):
            F=frac(n,w,k,c,x); q,Y=precios(n,w,k,c,x); N+=1
            mal+= not (Y<=F+1e-7 and F<=C[x]+1e-7 and q<=max(k,w-k+1)*F+1e-6)
            peor=max(peor,q/F/max(k,w-k+1)); rel=max(rel,C[x]/F)
esc(prueba='fraccionario',casos=N,fallos=mal,peor_precios=peor,max_C_entre_Cfrac=rel)
# 2. leerlo todo, coste 1, n=cw: exceso c*d
ok=[]
for n,w,k in [(6,3,2),(9,3,2),(8,4,2),(8,4,3),(10,5,3)]:
    C=certs(n,w,k,[1]*n); ok.append(n-min(C)==(n//w)*(max(k,w-k+1)-1))
esc(prueba='leer_todo',ok=ok)
# 3. transferencia con prueba secuencial por bit; reparto de riesgo igual o proporcional al coste
def sprt(b,p,A,rng):
    s=0;t=0; paso=math.log((1-p)/p); L=math.ceil(A/paso-1e-12)
    while abs(s)<L: s+=1 if (rng.random()<p)!=bool(b) else -1; t+=1
    return int(s>0),t
def decide(n,w,k,c,lee):
    m=w-k+1;res=list(c);R={};ans=[]
    for s in range(n-w+1):
        V=range(s,s+w)
        while True:
            a=sum(R.get(i)==1 for i in V);b=sum(R.get(i)==0 for i in V)
            if a>=k or b>=m: ans.append(a>=k);break
            M=max(k-a,m-b);S=sorted((i for i in V if i not in R),key=lambda i:res[i])[:M];e=res[S[0]]
            for i in S: res[i]-=e
            R[S[0]]=lee(S[0])
    return ans
n,w,k,p,delta=30,7,3,.1,.05; rng=random.Random(3)
D=(1-2*p)*math.log((1-p)/p); b=math.log((1-p)/p)
for nom,c in [('iguales',[1]*n),('dispares',[50 if i%6==0 else 1 for i in range(n)])]:
    for rep in ('igual','coste'):
        ds=[delta/n if rep=='igual' else delta*ci/sum(c) for ci in c]; T=4000; f=0; tot=0; cota=0
        for _ in range(T):
            x=[rng.random()<.45 for _ in range(n)]; g=[0]
            def lee(i):
                v,t=sprt(x[i],p,math.log((1-ds[i])/ds[i]),rng); g[0]+=c[i]*t; return v
            f+=decide(n,w,k,c,lee)!=[sum(x[s:s+w])>=k for s in range(n-w+1)]; tot+=g[0]
            pos=[0]
            def lee0(i): pos[0]+=c[i]*(math.log((1-ds[i])/ds[i])+b)/D; return int(x[i])
            decide(n,w,k,c,lee0); cota+=pos[0]
        esc(prueba='transferencia',costes=nom,reparto=rep,fallo=f/T,coste=tot/T,cota=cota/T+delta*sum(ci*(math.log((1-d)/d)+b)/D for ci,d in zip(c,ds)))
# 4. constante de g
mx=max(math.log(1/e)-(1-2*e)*math.log((1-e)/e) for e in np.linspace(1e-6,.5,200001)); esc(prueba='constante_g',max=mx)
print(time.time()-t0)

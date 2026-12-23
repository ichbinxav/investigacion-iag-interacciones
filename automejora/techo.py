"""Cuanto se puede ahorrar como MAXIMO por tener ya la operacion inventada (23-12-2026). No prueba ninguna maquina: es el techo.
Un aprendiz bayesiano exacto aprende UNA ley de 5 variables de 5 valores mirando estados al azar. Se compara:
  nueva      conoce el lenguaje (todas las formulas de hasta 3 operaciones de + - * max min) y sabe hacer tablas; no conoce la biblioteca
  biblioteca ademas sabe las 6 operaciones de la vida; le falta averiguar cual es, con que variables y con que desplazamiento
La ley verdadera sale de la biblioteca. En las formulas va sin desplazamiento, para que quepa en el lenguaje de la maquina nueva. Medida: observaciones hasta acertar >=95 % de 300 estados apartados y no volver a bajar.
Uso: techo.py DESDE HASTA salida.json | techo.py junta salidas..."""
import numpy as np, itertools as it, sys, json, time, math
np.seterr(all='ignore')
from scipy.special import gammaln
K,M=5,5; S=np.array(list(it.product(range(K),repeat=M)),dtype=np.int8); NS=len(S); G=np.random.default_rng(1); Q=G.permutation(NS)[:900]; OBS,EVA=np.arange(600),np.arange(600,900)
OPS=[lambda x,y:(x+y)%5,lambda x,y:(x-y)%5,lambda x,y:(x*y)%5,np.maximum,np.minimum]; PES=G.integers(1,2**61,900,dtype=np.int64)
CLASES=('formula de 2 operaciones','formula de 3 operaciones','tabla cualquiera de 2 variables','tabla cualquiera de 3 variables')
def hu(X): return (X.astype(np.int64)*PES).sum(-1)
def lenguaje():
    full=[[S[:,i] for i in range(5)]+[np.full(NS,c,np.int8) for c in range(5)]]; ya=set(hu(np.stack(full[0])[:,Q]).tolist())
    for n in (1,2):
        o=[]
        for a in full[-1]:
            for b in full[0]:
                for f in OPS:
                    for v in ((f(a,b),f(b,a)) if f is OPS[1] else (f(a,b),)):
                        h=int(hu(v[Q]))
                        if h not in ya: ya.add(h); o.append(v.astype(np.int8))
        full.append(o)
    F=[np.stack(x) for x in full]; q=[x[:,Q] for x in F]; out=[np.concatenate(q)]; H=np.array(sorted(ya))
    def mete(X):
        nonlocal H
        h,i=np.unique(hu(X),return_index=True); m=~np.isin(h,H,assume_unique=True); out.append(X[i[m]].astype(np.int8)); H=np.union1d(H,h[m])
    for f in OPS:
        for b in q[0]: mete(f(q[2],b)); mete(f(b,q[2])) if f is OPS[1] else None
        for a in q[1]: mete(f(a,q[1]))
    return F,np.concatenate(out)
def dep(f): T=f.reshape((K,)*M); return [j for j in range(M) if (np.diff(T,axis=j)!=0).any()]
def inst(f,vs):
    T=np.zeros((K,)*len(vs),np.int8); T[tuple(S[:,v] for v in vs)]=f
    return np.stack([(T[tuple(S[:,v] for v in p)]+c)%5 for p in it.permutations(range(M),len(vs)) for c in range(K)]).astype(np.int8)
def oper(clase,F,r):
    while True:
        if clase==0: f=F[2][int(r.integers(len(F[2])))]
        elif clase==1:
            a,b=(F[2],F[0]) if r.random()<.8 else (F[1],F[1]); f=OPS[int(r.integers(5))](a[int(r.integers(len(a)))],b[int(r.integers(len(b)))]).astype(np.int8)
        else: n=clase; T=r.integers(0,K,(K,)*n).astype(np.int8); vs=sorted(r.choice(M,n,replace=False)); f=T[tuple(S[:,v] for v in vs)]
        v=dep(f)
        if len(v)==(3 if clase in (0,1,3) else 2): return f,v
SUB=[s for k in range(4) for s in it.combinations(range(M),k)]; CEL=[sum((S[Q][:,i].astype(int)*K**p for p,i in enumerate(s)),np.zeros(900,int)) for s in SUB]
def tab(x,y,eps):
    "tablas: media bayesiana de subconjuntos de hasta 3 variables, celdas sin ver = no se"
    a=.02+eps/5; L=[];P=[]
    for s,c in zip(SUB,CEL):
        C=np.zeros((K**len(s),K)); np.add.at(C,(c[x],y),1); L.append((gammaln(K*a)-gammaln(C.sum(1)+K*a)).sum()+(gammaln(C+a)-gammaln(a)).sum()-math.log(4*math.comb(M,len(s)))); P.append(((C+a)/(C+a).sum(1,keepdims=True))[c[EVA]])
    L=np.array(L); m=L.max(); w=np.exp(L-m); return sum(z*p for z,p in zip(w,P))/w.sum(), m+math.log(w.sum())
def corre(H,lp,ver,eps,r,tope):
    x=r.permutation(np.resize(OBS,tope)) if tope>600 else r.choice(OBS,tope,replace=False); y=ver[x].copy(); q=r.random(tope)<eps; y[q]=r.integers(5,size=q.sum()); a,b=math.log(1-eps+eps/5+1e-9),math.log(eps/5+1e-9); L=lp.copy(); ult=0; v=ver[EVA]; vivo=np.arange(len(H))
    for n in range(1,tope+1):
        L+=np.where(H[vivo,x[n-1]]==y[n-1],a,b)
        if n in (12,30): k=L>L.max()-40; vivo,L=vivo[k],L[k]
        if n<=30 or n%4==0 and n<=120 or n%20==0:
            k=np.argsort(-L)[:200]; m=L[k[0]]; w=np.exp(L[k]-m); P=np.stack([w@(H[vivo[k]][:,EVA]==c) for c in range(5)],1); P/=P.sum(1,keepdims=True); eF=m+math.log(np.exp(L-m).sum())+math.log(.5)
            T,eT=tab(x[:n],y[:n],eps); eT+=math.log(.5); z=1/(1+math.exp(min(50,max(-50,eF-eT)))); P=(1-z)*P+z*T
            if (P.argmax(1)==v).mean()<.95: ult=n
            elif n-ult>80: break
    return ult+1
if sys.argv[1]=='junta':
    R=np.array(sum((json.load(open(f))['filas'] for f in sys.argv[2:]),[])); n=len({x[1] for x in R.tolist()}); print(f'{n} bibliotecas por fila. Observaciones medias para aprender UNA ley'); print(f"{'operacion':34s} ruido  nueva  con biblioteca  ahorro [95 %]  desv. del log")
    g=np.random.default_rng(0)
    for c in range(4):
        for e in (0.,.1):
            q=R[(R[:,0]==c)&(R[:,2]==e)]; a,b=q[:,3],q[:,4]; I=g.integers(0,len(q),(4000,len(q))); d=100*(1-b[I].mean(1)/a[I].mean(1)); print(f'{CLASES[c]:34s} {e:4}  {a.mean():6.1f}  {b.mean():6.1f}      {100*(1-b.mean()/a.mean()):5.1f} % [{np.percentile(d,2.5):.0f} a {np.percentile(d,97.5):.0f}]   {np.log(b/a).std():.2f}')
    sys.exit()
t0=time.time(); F,B=lenguaje(); print('formulas distintas de 1, 2 y hasta 3 operaciones:',len(F[1]),len(F[2]),len(B),f'{time.time()-t0:.0f} s',flush=True); R=[]
for s in range(int(sys.argv[1]),int(sys.argv[2])):
    for c in range(4):
        r=np.random.default_rng([4400,c,s]); L=[inst(*oper(c,F,r))[:,Q] for _ in range(6)]; I=L[int(r.integers(6))]; ver=I[int(r.integers(len(I)//K))*K+(0 if c<2 else int(r.integers(K)))]; bib=np.unique(np.concatenate(L),axis=0)
        for e in (0.,.1):
            o=lambda H,lp: corre(H,lp,ver,e,np.random.default_rng([4401,c,s]),600)
            R.append((c,s,e,o(B,np.full(len(B),-math.log(len(B)))),o(np.concatenate([bib,B]),np.concatenate([np.full(len(bib),math.log(.8/len(bib))),np.full(len(B),math.log(.2/len(B)))])),len(bib)))
json.dump(dict(formulas=len(B),filas=R),open(sys.argv[3],'w')); print(len(R),f'{time.time()-t0:.0f} s')

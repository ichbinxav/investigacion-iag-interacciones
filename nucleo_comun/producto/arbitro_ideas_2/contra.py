import itertools, random, math, json, numpy as np
from scipy.optimize import linprog
def di(*a): print(*a,flush=True)
# 1
n=8; x=[3,1,4,1,5,9,2,6]; s=0; r=0; ok=True
for k in range(n): s+=x[k]; r+=1; ok&= s==sum(x[:k+1])
di('1 prefijos-suma B=1: L1',n*(n+1)//2,'lecturas reales',r,'respuestas exactas',ok)
# 2: r(x)=|x-5|, puntos 0 y 10 alternos
def perez(k,T):
    A=[];e=0
    for t in range(T):
        p=10*(t%2)
        if not any(abs(p-a)<abs(a-5) or p==a for a in A): e+=1;A=(A+[p])[-k:]
    return e
di('2 T=1000: 1 ancla',perez(1,1000),'2 anclas',perez(2,1000),'O=2, cota alfa=.5:',4*2)
# 3: eps=.25 L=g=.5, 3 casos; politica determinista = funcion del historial
e,L,g,T=.25,.5,.5,3
hs=[h for t in range(T) for h in itertools.product((0,1),repeat=t)]
seqs=list(itertools.product((0,1),repeat=T)); pol=[]
for d in itertools.product((0,1),repeat=len(hs)):
    D=dict(zip(hs,d)); reg=[]; ok=True   # informacion completa: favorece a la determinista
    for q in seqs:
        W=0;R=0
        for t in range(T):
            z=g if q[t] else -L
            if D[q[:t]]: W+=z
            else: R+=z
            W+=e; ok&=W>=-1e-12
        reg.append(R)
    if ok: pol.append(reg)
M=np.array(pol); r=linprog(np.r_[np.zeros(len(M)),1],A_ub=np.c_[M.T,-np.ones(len(seqs))],b_ub=np.zeros(len(seqs)),A_eq=[np.r_[np.ones(len(M)),0]],b_eq=[1],bounds=[(0,None)]*len(M)+[(None,None)])
di('3 reglas con tope seguro',len(M),'mejor peor-caso determinista',M.max(1).min(),'con azar y mismo tope',round(r.fun,4))
# 4 (centesimas enteras)
W=S=N=0;T=5000
for t in range(T):
    i=W+1>=20; z=-20 if i else 80; S+=z; N+=z*i; W+=1+z*i
di('4 peor caso monedero a=.2 eps=.01: siempre',S/T,'% ; monedero',N/T,'%')
# 5
eps=.26;c=.1;di('5a K=2, S inutil, c=.1, eps=.26: A',eps/.5,'a*',round(1/(2*(1-c)),3),'coste cascada',round(c+(1-c)*(1-eps/.5),3),'coste a ciegas con sorteo',1-eps/.5)
di('5b c=.5 sin reutilizar, A=1: coste',.5+1*(1-1))
rng=np.random.default_rng(0); n=20000; s=np.where(rng.random(n)<.1,0,rng.integers(1,10**9,n)); y=np.where(s==0,rng.integers(0,2,n),s%2)
z=y[s==0];k=len(z)//2; dif=(z[:k]!=z[k:2*k]).mean(); u,ct=np.unique(s[s>0],return_counts=True); o=(ct//2).sum()
di('5c gemelos por coincidencia: G estimada',round(dif*k/(k+o),3),'G verdadera .05; umbral imposibilidad (c=.1, eps=.01)',round(.02+.5*(1-1/1.8),3),'A real >= .9, coste <=',.1+.9*.1)
# 6
mx=0;N=0
for n in (3,4,5,6):
  for k in range(1,n+1):
    S=[c for m in range(n+1) for c in itertools.combinations(range(n),m)]; F=list(itertools.combinations(range(n),k))
    A0=np.array([[1. if not set(a)&set(m) else 0. for m in S] for a in F]); co=np.array([len(m) for m in S]+[0.])
    h=[math.comb(n-m,k)/math.comb(n,k) for m in range(n+1)]
    for al in (.05,.2,.4):
      for be in (.01,.1,.3):
        r=linprog(co,A_ub=np.c_[A0,np.zeros(len(F))],b_ub=[be]*len(F),A_eq=[np.ones(len(S)+1)],b_eq=[1],bounds=[(0,None)]*len(S)+[(0,al)],method='highs')
        t=be/(1-al); m=next(m for m in range(n+1) if h[m]<=t); inv=0 if m==0 else m-1+(h[m-1]-t)/(h[m-1]-h[m]); mx=max(mx,abs(r.fun-(1-al)*inv)); N+=1
di('6 casos',N,'dif max',mx)
for al in (0,.01,.05,.1): di('  k min para 50%, beta=.01, n grande, alfa',al,next(k for k in range(1,20) if (1-al)*(1-(.01/(1-al))**(1/k))<=.5))
# 7
src=open('../parada/prueba.py').read().split('def optimo')[0]; exec(src)
for n in (3,4):
    H=8; S=[];w=0;cur=[H]+[0]*(n-1); F=8
    def fase(cur,w,g):
        cur=list(cur);o=[]
        for s in range(H):
            for i in range(n):
                if i==g: cur[i]=H if i==w else min(H,cur[i]+1)
                elif i==w: cur[i]=max(0,cur[i]-1)
            o.append(tuple(cur))
        return o
    S=[tuple(cur)]; q0=corre(S,1,[1]*n)[0]
    for f in range(F):
        g=max(range(n),key=lambda g:corre(S+fase(cur,w,g),1,[1]*n)[0]); o=fase(cur,w,g); S+=o; cur=o[-1]; w=g
    di('7 n',n,'lecturas por fase',(corre(S,1,[1]*n)[0]-q0)/F,'OPT por fase 1')

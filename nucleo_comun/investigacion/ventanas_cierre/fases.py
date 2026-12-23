# Algoritmo por fases (Teorema R1) frente al del Teorema 6; y paso 2 secuencial del Teorema 7 (Teorema R2).
import math,random,itertools,time,sys
import numpy as np
from scipy.optimize import linprog
t0=time.time()
def criticos(n,w,k,x):
    m=w-k+1;A=set()
    for s in range(n-w+1):
        g=[i for i in range(s,s+w) if x[i]];r=k
        if len(g)<k:g=[i for i in range(s,s+w) if not x[i]];r=m
        A|=set(itertools.combinations(g,len(g)-r+1))
    return [a for a in A if not any(set(b)<set(a) for b in A)] if len(A)<60 else list(A)
def frac(n,A,c):
    M=np.zeros((len(A),n))
    for j,a in enumerate(A):M[j,list(a)]=-1
    z=linprog(c,A_ub=M,b_ub=-np.ones(len(A)),bounds=(0,None),method='highs');return z.fun,z.x
def sprt(v,p,eps,rng):
    b=math.log((1-p)/p);L=max(1,math.ceil(math.log((1-eps)/eps)/b-1e-12));s=t=0
    while abs(s)<L:t+=1;s+=(1 if v else -1)*(1 if rng.random()>p else -1)
    return int(s>0),t
def precios(n,w,k,c,lee,tope=1e300):
    m=w-k+1;res=list(c);R={};ans=[];g=0
    for s in range(n-w+1):
        V=range(s,s+w)
        while 1:
            a=sum(R.get(i)==1 for i in V);b=sum(R.get(i)==0 for i in V)
            if a>=k or b>=m:ans.append(a>=k);break
            S=sorted((i for i in V if i not in R),key=lambda i:res[i])[:max(k-a,m-b)];e=res[S[0]]
            if g+c[S[0]]>tope*(1+1e-12):return None
            for i in S:res[i]-=e
            g+=c[S[0]];R[S[0]]=lee(S[0])
    return ans
def fases(n,w,k,c,x,p,dl,rng):
    M=max(k,w-k+1);B=set()
    for ci in c:
        for j in range(math.floor(math.log2(ci/w))-1,math.ceil(math.log2(n*ci))+2):
            if 2.**(j-1)<=n*ci and 2.**j>=ci/w:B.add(j)
    Bs=sorted(B);j=Bs[0];gasto=[0]
    while 1:
        s=max(q for q in Bs if q<=j);d=dl/(2*len(Bs))*2.**-(j-s)
        def lee(i):
            v,t=sprt(x[i],p,d/n,rng);gasto[0]+=c[i]*t;return v
        r=precios(n,w,k,c,lee,M*2.**s)
        if r is not None:return r,gasto[0]
        j+=1
def verdad(n,w,k,x):return [sum(x[s:s+w])>=k for s in range(n-w+1)]
rng=random.Random(11);p=.1;D=(1-2*p)*math.log((1-p)/p);out=open('fases.txt','w')
def di(*a):print(*a,flush=True);print(*a,file=out,flush=True)
di('A) 110, costes (1,1,H), delta .05: coste medio viejo (T6) y nuevo (R1), fallos')
for H in (1,100,10**4,10**6):
    T=6000;g=[0,0];f=[0,0];c=(1,1,H);x=(1,1,0)
    for _ in range(T):
        q=[0]
        def lee(i):
            v,t=sprt(x[i],p,.05/3,rng);q[0]+=c[i]*t;return v
        r=precios(3,3,2,c,lee);g[0]+=q[0];f[0]+=r!=[True]
        r,q1=fases(3,3,2,c,x,p,.05,rng);g[1]+=q1;f[1]+=r!=[True]
    di(H,'viejo %.2f (exacto %.2f) nuevo %.2f'%(g[0]/T,4.8802+.05880*H,g[1]/T),'fallos',f[0]/T,f[1]/T)
di('B) n=12 w=5 k=3, costes 1 o 10^4, cadenas al azar: coste/(C* ln(1/2.4d)/D)')
for dl in (.05,1e-3,1e-6):
    ra=[[],[]];f=[0,0]
    for _ in range(400):
        c=[rng.choice((1,1,10**4)) for _ in range(12)];x=[int(rng.random()<.5) for _ in range(12)];lb=frac(12,criticos(12,5,3,x),c)[0]*math.log(1/(2.4*dl))/D;q=[0]
        def lee(i):
            v,t=sprt(x[i],p,dl/12,rng);q[0]+=c[i]*t;return v
        r=precios(12,5,3,c,lee);ra[0].append(q[0]/lb);f[0]+=r!=verdad(12,5,3,x)
        r,q1=fases(12,5,3,c,x,p,dl,rng);ra[1].append(q1/lb);f[1]+=r!=verdad(12,5,3,x)
    di(dl,'viejo media %.2f max %.1f | nuevo media %.2f max %.1f'%(np.mean(ra[0]),max(ra[0]),np.mean(ra[1]),max(ra[1])),'fallos',f)
di('C) R2 (tanteo + confirmacion secuencial segun C*), n=9 w=9 k=5 coste 1: coste*D/ln(1/d); objetivo C*')
memo={}
def opt(n,w,k,x):
    x=tuple(x)
    if x not in memo:
        A=criticos(n,w,k,x);M=np.zeros((len(A),n))
        for j,a in enumerate(A):M[j,list(a)]=1
        memo[x]=(M,)+frac(n,A,[1]*n)
    return memo[x]
def r2(n,w,k,x,dl,rng):
    b=math.log((1-p)/p);g=0;e1=1/(n*max(2,math.log(1/dl)));xh=[]
    for v in x:
        r,t=sprt(v,p,e1,rng);g+=t;xh.append(r)
    M,C,u=opt(n,w,k,xh);a=math.log(2/dl);l=np.zeros(n);N=np.zeros(n);tope=2*u*a/D+1;tau=0;h=1/u.max()/2
    while 1:
        if (M@l).min()>=a:return verdad(n,w,k,xh),g
        tau+=h;q=np.ceil(u*tau-1e-9)
        if (q>tope).any():break
        for i in np.where(q>N)[0]:
            for _ in range(int(q[i]-N[i])):
                l[i]+=b*(1 if (rng.random()>p)==(xh[i]==x[i]) else -1);g+=1
        N=np.maximum(q,N)
    y=[]
    for v in x:
        r,t=sprt(v,p,dl/2/n,rng);g+=t;y.append(r)
    return verdad(n,w,k,y),g
for nom,x in (('todo unos',[1]*9),('7 unos',[1]*7+[0,0]),('5 unos',[1]*5+[0]*4)):
    for dl in (.05,1e-3,1e-6,1e-12,1e-24,1e-48,1e-96):
        T=150;s=f=0;t6=0
        for _ in range(T):
            r,g=r2(9,9,5,x,dl,rng);s+=g;f+=r!=[True];q=[0]
            def lee(i):
                v,t=sprt(x[i],p,dl/9,rng);q[0]+=t;return v
            precios(9,9,5,[1]*9,lee);t6+=q[0]
        L=math.log(1/dl);di(nom,'d=%.0e'%dl,'C*=%.3f R2 %.3f T6 %.3f'%(opt(9,9,5,x)[1],s/T*D/L,t6/T*D/L),'fallos',f,'t%.0f'%(time.time()-t0))
        if time.time()-t0>50:sys.exit('corte')

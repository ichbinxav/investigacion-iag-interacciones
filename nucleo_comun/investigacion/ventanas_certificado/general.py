# Comprueba el teorema general en problemas finitos de 4 estados, por enumeracion de todos los arboles reducidos.
import random,itertools,time,numpy as np
from functools import lru_cache
from fractions import Fraction as F
from scipy.optimize import linprog
Dm=26
def prob(X,Q):  # Q: tuplas de respuestas
    n=len(X)
    @lru_cache(None)
    def K(x,r):
        if not any(r):return 0
        b=10**9
        for q in Q:
            s=tuple(max(0,r[y]-(q[y]!=q[x])) for y in range(n))
            if s!=r:b=min(b,1+K(x,s))
        return b
    def frac(x):
        o=[y for y in range(n) if y!=x]
        r=linprog([1]*len(Q),A_ub=[[-int(q[y]!=q[x]) for q in Q] for y in o],b_ub=[-1]*(n-1),method='highs');return F(r.fun).limit_denominator(60)
    def hojas(S,H):
        if len(S)==1:return [{S[0]:H}]
        out=[]
        for j,q in enumerate(Q):
            g={}
            for x in S:g.setdefault(q[x],[]).append(x)
            if len(g)<2:continue
            for c in itertools.product(*[hojas(tuple(v),H+(j,)) for v in g.values()]):
                m={}
                for e in c:m.update(e)
                out.append(m)
        return out
    T=hojas(tuple(range(n)),());Cs=[frac(x) for x in range(n)]
    A=[];B=[]
    for d in range(1,Dm+1):
        L=np.array([[len(t[x])+K(x,tuple(0 if y==x else max(0,d-sum(Q[j][y]!=Q[j][x] for j in t[x])) for y in range(n))) for x in range(n)] for t in T],float)
        Cd=np.array([K(x,tuple(0 if y==x else d for y in range(n))) for x in range(n)],float);cs=np.array([float(c) for c in Cs])
        for M,o in (((L-d*cs)/cs,A),((L-Cd)/Cd*d,B)):
            U=np.unique(np.round(M,12),axis=0);r=linprog([0]*len(U)+[1],A_ub=np.hstack([U.T,-np.ones((n,1))]),b_ub=np.zeros(n),A_eq=[[1]*len(U)+[0]],b_eq=[1],bounds=[(0,None)]*len(U)+[(None,None)],method='highs');o.append(r.fun)
    return Cs,A,B,len(T)
def periodo(A):
    for p in range(1,9):
        ini=next((i for i in range(Dm-p) if all(abs(A[j]-A[j+p])<1e-7 for j in range(i,Dm-p))),None)
        if ini is not None and Dm-ini>=2*p+4:return p,ini+1
    return None
if __name__=='__main__':
    t=time.time();X=range(4)
    Cs,A,B,_=prob(X,[(0,1,1,0),(0,1,0,1),(0,0,1,1)]);print('caracteres de F2^2: C*',Cs[0],'A_d',np.round(A[:6],4),'d(R_d-1)',np.round(B[:4],4),flush=True)
    for n in (3,4):
        Cs,A,B,_=prob(range(n),[tuple(int(i==j) for i in range(n)) for j in range(n)]);print('aguja',n,'A_d',np.round(A[:3],5),'formula',(n-2)*(n+1)/2/n)
    random.seed(1);tot=ok=mon=0;per={};ini=0
    while tot<60 and time.time()-t<40:
        Q=random.sample([q for q in itertools.product((0,1,2),repeat=4) if len(set(q))>1],random.choice((3,4)))
        if any(all(q[a]==q[b] for q in Q) for a,b in itertools.combinations(X,2)):continue
        Cs,A,B,nt=prob(X,Q);p=periodo(A);tot+=1;ok+=p is not None
        if p is None:print('SIN PERIODO',Q,np.round(A,4))
        else:per[p[0]]=per.get(p[0],0)+1;ini=max(ini,p[1])
        if all(c.denominator==1 for c in Cs):mon+=all(A[i+1]<=A[i]+1e-9 for i in range(Dm-1)) and p[0]==1
        else:mon+=1
        assert min(A)>-1e-9
    print('al azar',tot,'periodicos',ok,'periodos',per,'inicio maximo',ini,'monotonia si C* entero',mon,round(time.time()-t,1),'s')

"""Finite minimax game for clean-branch competitive ratio. d=f+1."""
from functools import lru_cache
import sys,math,json
import numpy as np
from fractions import Fraction as F
from scipy.optimize import linprog


def graph(n,B):
    tests=[(i,j,(1<<j)-(1<<i)) for i in range(n) for j in range(i+1,min(n,i+B)+1)]
    full=(1<<(1<<n))-1
    yes=[sum(1<<x for x in range(1<<n) if q&x) for i,j,q in tests]
    nodes=[];term=[]
    @lru_cache(None)
    def create(S,h):
        if S&(S-1)==0:
            term.append((S.bit_length()-1,h));return -len(term)
        children=[]
        for a,Y in enumerate(yes):
            hi=S&Y
            if hi and hi!=S:
                H=h|1<<a
                children.append((a,create(S^hi,H),create(hi,H)))
        nodes.append(children)
        return len(nodes)-1
    root=create(full,0);print('graph',n,B,len(nodes),len(term),flush=True)
    return tests,nodes,term
def cert(x,n,B):
    r=p=0
    for i in range(n):
        if x>>i&1:p+=1;r=0
        else:p+=int(r%B==0);r+=1
    return p
def terminal(n,B,tests,x,h,d):
    y=[x>>i&1 for i in range(n)]
    hist=[(i,j,int(bool(x&q))) for a,(i,j,q) in enumerate(tests) if h>>a&1]
    # residual interval multicover for arbitrary B
    need=[d]*n
    for i,j,z in hist:
        if not z:
            for k in range(i,j):need[k]-=1
        elif sum(y[i:j])==1:need[y.index(1,i,j)]-=1
    c=len(hist)
    for i in range(n):
        if need[i]<=0:continue
        t=need[i];c+=t
        if not y[i]:
            for j in range(i,min(i+B,n)):
                if y[j]:break
                need[j]-=t
    return c
def solve(n,B,d,G):
    tests,nodes,term=G;N=1<<n
    C=[cert(x,n,B)*d for x in range(N)]
    price=[terminal(n,B,tests,x,h,d) for x,h in term]
    import ctypes as ct
    lib=ct.CDLL('./fast.so')
    lib.opt.restype=ct.c_double;lib.opt.argtypes=[ct.c_int,ct.c_int]+[ct.c_void_p]*4
    L=len(term)+len(nodes)
    offset=np.cumsum([0]+[len(z) for z in nodes],dtype=np.int32)
    pairs=np.array([(l%L,r%L) for z in nodes for a,l,r in z],dtype=np.int32)
    who=np.array([x for x,h in term]);costs=np.array(price)
    def fastbest(w):
        vs=np.empty(L);vs[len(nodes):]=(w[who]*costs)[::-1]
        policy=np.empty(len(nodes),dtype=np.int32)
        v=lib.opt(len(nodes),0,offset.ctypes.data,pairs.ctypes.data,vs.ctypes.data,policy.ctypes.data)
        col=[0]*N
        def walk(i):
            if i<0:
                x=term[-1-i][0];col[x]=price[-1-i];return x
            a,l,r=nodes[i][policy[i]]
            return [a,walk(l),walk(r)]
        return v,col,walk(len(nodes)-1)
    def best(w):
        vs=[0]*len(nodes)+[w[x]*price[t] for t,x in reversed(list(enumerate(x for x,h in term)))]
        policy=[]
        for i,kids in enumerate(nodes):
            v,k=min((vs[l]+vs[r],k) for k,(a,l,r) in enumerate(kids))
            vs[i]=v;policy.append(k)
        col=[0]*N
        def walk(i):
            if i<0:
                x=term[-1-i][0];col[x]=price[-1-i];return x
            a,l,r=nodes[i][policy[i]]
            return [a,walk(l),walk(r)]
        t=walk(len(nodes)-1);return vs[len(nodes)-1],col,t
    cols=[];trees=[];Cnp=np.array(C)
    def add(w):
        v,col,t=fastbest(w)
        if col not in cols:cols.append(col);trees.append(t)
        return v
    add(np.ones(N)/Cnp)
    for it in range(500):
        A=np.array(cols)/Cnp
        res=linprog([0]*N+[-1],A_ub=np.c_[-A,np.ones(len(A))],b_ub=np.zeros(len(A)),A_eq=[[1]*N+[0]],b_eq=[1],bounds=(0,None),method='highs',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
        assert res.success
        z=res.x;v=add(z[:-1]/Cnp)
        if v>=z[-1]-1e-8:break
    def probs(vals):
        raw=[max(F(0),F(float(x)).limit_denominator(10000000)) for x in vals]
        return [v/sum(raw) for v in raw]
    q=probs(z[:-1]);p=probs(-res.ineqlin.marginals)
    weights=[q[x]/C[x] for x in range(N)]
    D=math.lcm(*(w.denominator for w in weights))
    lo=F(best([int(w*D) for w in weights])[0],D)
    hi=max(sum(p[i]*cols[i][x] for i in range(len(p)))/C[x] for x in range(N))
    assert lo<=hi
    print('value',n,B,d,it,str(lo)[:80],str(hi)[:80],float(lo),float(hi),lo==hi,flush=True)
    json.dump(dict(n=n,B=B,d=d,lower=str(lo),upper=str(hi),q=list(map(str,q)),trees=[(str(pi),t) for pi,t in zip(p,trees) if pi]),open(f'proofs/n{n}b{B}d{d}.json','w'))
if __name__=='__main__':
    n,B=map(int,sys.argv[1:3]);g=graph(n,B)
    for d in map(int,sys.argv[3:]):solve(n,B,d,g)

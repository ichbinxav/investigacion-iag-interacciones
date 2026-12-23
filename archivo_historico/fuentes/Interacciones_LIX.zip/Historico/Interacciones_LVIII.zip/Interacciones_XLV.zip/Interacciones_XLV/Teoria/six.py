from game import cert,terminal
import numpy as np,ctypes as ct,sys,json,math,sympy as sp
from scipy.optimize import linprog
from fractions import Fraction as F
L=ct.CDLL('./six.so');L.setup()
L.price.argtypes=[ct.c_void_p]*2;L.price.restype=ct.c_double
L.exact.argtypes=[ct.c_void_p]*2;L.exact.restype=ct.c_int64
X=range(64);rev=[int(format(x,'06b')[::-1],2) for x in X]
T=[(i,j,(1<<j)-(1<<i)) for i in range(6) for j in range(i+1,7)]
flip=[next(i for i,(_,_,v) in enumerate(T) if v==rev[m]) for _,_,m in T]
groups=[sorted(set((x,rev[x]))) for x in X if x<=rev[x]]
K=len(groups)
def mirror(t):
 if type(t)==int:return rev[t]
 a,l,r=t;return [flip[a],mirror(l),mirror(r)]
def solve(d):
 L.build(d)
 C=[cert(x,6,6)*d for x in X]
 cols=[];trees=[]
 def add(q):
    w=np.zeros(64)
    for u,g in zip(q,groups):
        for x in g:w[x]=u/len(g)/C[x]
    out=np.zeros(127,np.int32);v=L.price(w.ctypes.data,out.ctypes.data)
    it=iter(map(int,out));cost=[0]*64
    def tree(h):
        a=next(it)
        if a<0:
            x=-1-a;cost[x]=terminal(6,6,T,x,h,d);return x
        h|=1<<a;return [a,tree(h),tree(h)]
    t=tree(0)
    assert abs(w@cost-v)<1e-8
    vec=[F(sum(cost[x] for x in g),len(g)*C[g[0]]) for g in groups]
    if vec not in cols:cols.append(vec);trees.append(t)
    return v
 add([1/K]*K)
 for it in range(1500):
    A=np.array(cols,dtype=float)
    res=linprog([0]*K+[-1],A_ub=np.c_[-A,np.ones(len(A))],b_ub=np.zeros(len(A)),A_eq=[[1]*K+[0]],b_eq=[1],bounds=(0,None),method='highs',options={'dual_feasibility_tolerance':1e-10,'primal_feasibility_tolerance':1e-10})
    assert res.success
    q=res.x[:-1];p=-res.ineqlin.marginals;r=res.x[-1]
    v=add(q)
    if v>=r-1e-9:break
 print('lp',d,it,v,r,flush=True)
 def restore(weights,errors,matrix):
    sup=np.flatnonzero(weights>1e-9);tight=np.flatnonzero(abs(errors)<1e-8)
    rows=[[matrix[i][j] for j in sup]+[-1] for i in tight]+[[1]*len(sup)+[0]]
    sol=next(iter(sp.linsolve((sp.Matrix(rows),sp.Matrix([0]*len(tight)+[1])))))
    assert all(x.is_Rational and x>=0 for x in sol)
    out=[F(0)]*len(weights)
    for i,x in zip(sup,sol):out[i]=F(x)
    return out,F(sol[-1])
 P,R=restore(p,p@A-r,list(zip(*cols)))
 Q,S=restore(q,A@q-r,cols)
 assert R==S
 qx=[F(0)]*64
 for g,u in zip(groups,Q):
    for x in g:qx[x]=u/len(g)
 W=[qx[x]/C[x] for x in X];D=math.lcm(*(w.denominator for w in W))
 assert sum(W)*D*(6*d+21)<2**62
 w=np.array([int(a*D) for a in W],np.int64);out=np.zeros(127,np.int32)
 lo=F(L.exact(w.ctypes.data,out.ctypes.data),D)
 hi=max(sum(pi*row[j] for pi,row in zip(P,cols)) for j in range(K))
 print(d,'exact',lo,hi,'gamma',(lo-1)*d,'denom',D,flush=True)
 assert lo==R==hi
 mixture=[(str(pi/2),t) for pi,b in zip(P,trees) if pi for t in (b,mirror(b))]
 json.dump(dict(n=6,B=6,d=d,lower=str(lo),upper=str(hi),q=list(map(str,qx)),trees=mixture),open(f'proofs/n6b6d{d}.json','w'))
for d in map(int,sys.argv[1:]):
 try:solve(d)
 except Exception:
    import traceback;traceback.print_exc()

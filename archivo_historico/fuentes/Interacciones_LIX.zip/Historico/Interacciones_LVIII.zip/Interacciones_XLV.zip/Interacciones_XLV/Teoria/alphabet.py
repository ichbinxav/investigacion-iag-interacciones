"""Upper certificate via prefix trees. LP builds candidate, checks use rational arithmetic."""
from fractions import Fraction as F
import numpy as np,sys,json
from functools import lru_cache
from scipy.optimize import linprog

def matrix(t,B,d):
    rows=[]
    def visit(t,path):
        if type(t)==int:
            j=t;assert len(rows)==j
            rows.append([len(path)-int(j>0)-min(d,sum(j<a<=j+1+k for a in path)) for k in range(B+1)])
        else:
            a,l,r=t;visit(l,path+[a]);visit(r,path+[a])
    visit(t,[]);return np.array(rows)
def bound(B,d):
    m=B+1;C=np.array([1]+[2]*(B-1)+[1]);trees=[];cols=[]
    def price(w):
        s=w.sum(axis=1);s=np.r_[0,np.cumsum(s)]
        @lru_cache(None)
        def solve(l,h,right):
            if l==h:
                return -sum(w[l,k]*(int(l>0)+sum(a<=l+1+k for a in right)) for k in range(m)),l
            best=float('inf')
            for a in range(l+1,h+1):
                u,left=solve(l,a-1,((a,)+right)[:d]);v,r=solve(a,h,right)
                if u+v<best:best=u+v;z=[a,left,r]
            return best+s[h+1]-s[l],z
        v,t=solve(0,B,())
        A=matrix(t,B,d)
        assert abs(v-np.sum(A*w))<1e-8
        if t not in trees:trees.append(t);cols.append(A.flatten())
        return v
    price(np.ones((m,m)))
    pot=np.array([np.eye(m)[i]-np.eye(m)[j] for i in range(m) for j in range(m)])[:,:-1]
    for it in range(500):
        n=len(cols)
        out=linprog([0]*(n+B)+[1],A_ub=np.c_[np.array(cols).T,pot,-np.repeat(C,m)],b_ub=np.zeros(m*m),
                    A_eq=[[1]*n+[0]*m],b_eq=[1],method='highs')
        assert out.success
        v=price(-out.ineqlin.marginals.reshape((m,m)))
        if v>=out.fun-1e-8:break
    phi=[F(float(z)).limit_denominator(100000) for z in out.x[n:-1]]+[F(0)]
    P=[F(float(z)).limit_denominator(100000) for z in out.x[:n]]
    W=[(str(p/sum(P)),t) for p,t in zip(P,trees) if p]
    obj=dict(B=B,d=d,phi=list(map(str,phi)),trees=W)
    with open(f'prefix{d}.json','w') as stream:json.dump(obj,stream)
    print(B,d,it,len(W),out.fun,1+out.fun/d,flush=True)
for d in map(int,sys.argv[1:]):bound(16,d)

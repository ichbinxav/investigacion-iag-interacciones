"""A relaxation of clean-branch search with fixed prices on witness positions."""
import numpy as np,sys,json
from scipy.optimize import linprog
from fractions import Fraction
from functools import lru_cache
n=int(sys.argv[1]);mode=int(sys.argv[2])
X=[x for x in range(1<<n) if ((x^(x>>1))&((1<<(n-1))-1)).bit_count()<=mode] if mode<n else list(range(1<<n))
N=len(X);tests=[(1<<j)-(1<<i) for i in range(n) for j in range(i+1,n+1)]
Y=[sum(1<<i for i,x in enumerate(X) if x&m) for m in tests]
A=[];C=[];index={};v=N
for i,x in enumerate(X):
 c=x.bit_count();r=[]
 for j in range(n):
    if not (x>>j&1):
        if j==0 or x>>(j-1)&1:r.append([]);c+=1
        index[i,j]=v;r[-1].append(v);v+=1
 C.append(c)
 for run in r:A.append((i,run))
E=np.zeros((len(A)+1,v));E[0,:N]=np.array(C)+1
for h,(i,r) in enumerate(A,1):E[h,i]=-1;E[h,r]=1
D=np.zeros((N,len(tests),v),dtype=np.int8)
for i,x in enumerate(X):
 for a,m in enumerate(tests):
    s=(x&m).bit_count()
    if s!=1:D[i,a,i]=1
    if not s:
        for j in range(n):
            if m>>j&1:D[i,a,index[i,j]]=-1
states={};ops=[]
def visit(s):
 if s in states:return states[s]
 if s&(s-1)==0:return -1
 rows=[]
 for a,t in enumerate(Y):
    u=t&s
    if not u or u==s:continue
    rows.append((a,visit(u),visit(s^u)))
 states[s]=len(ops);ops.append((s,rows))
 return states[s]
root=visit((1<<N)-1)
print(n,N,v,len(ops),flush=True)
members=np.array([[i for i in range(N) if s>>i&1] for s,_ in ops],dtype=object)
def price(q):
 loss=D.astype(q.dtype)@q
 dp=[0]*(len(ops)+1);picks=[]
 for k,(s,rows) in enumerate(ops):
    prices=loss[members[k]].sum(0)
    dp[k],a,l,r=min((prices[a]+dp[l]+dp[r],a,l,r) for a,l,r in rows);picks.append((a,l,r))
 row=np.zeros(v,dtype=int)
 def walk(k):
    if k<0:return
    a,l,r=picks[k];row[:]+=D[members[k],a].sum(0);walk(l);walk(r)
 walk(root)
 return dp[root],row
q=np.ones(v);cols=[];best=-1
for j in range(350):
 z,row=price(q);cols.append(np.r_[-row,1])
 if j and z>best:
    best=z
    if j%5==0:print(j,best,flush=True)
    w=np.rint(q*10**7).astype(np.int64)
    for i,r in A:
        w[r[np.argmax(w[r])]]+=w[i]-sum(w[r])
    assert min(w)>=0
    exact,_=price(w)
    den=sum(int(w[i])*(C[i]+1) for i in range(N))
    a=Fraction(int(exact),den)
    open(f'cert{n}-{mode}.json','w').write(json.dumps([X,w.tolist(),str(a)]))
 if j and z>=res.x[-1]-1e-8:break
 res=linprog([0]*v+[-1],A_ub=cols,b_ub=np.zeros(len(cols)),A_eq=np.c_[E,np.zeros(len(E))],b_eq=[1]+[0]*len(A),method='highs')
 q=res.x[:-1]
print('best',a,float(a),flush=True)

"""Known maximum-weight closure reduction; nonnegative integer pair rewards and document costs."""
import numpy as np,time,itertools
import networkx as nx
def solve(n,a,b,w,c):
 a,b,w,c=map(np.asarray,(a,b,w,c))
 if not all(np.issubdtype(x.dtype,np.integer) for x in (a,b,w,c)) or min(w)<0 or min(c)<=0:raise ValueError('positive costs and nonnegative integer weights required')
 G=nx.DiGraph();s='s';t='t';G.add_nodes_from([s,t]);inf=int(sum(map(int,w)))+1
 for j,cc in enumerate(c):G.add_edge(j,t,capacity=int(cc))
 for e,(i,j,v) in enumerate(zip(a,b,w)):
  if not v:continue
  k=n+e;G.add_edge(s,k,capacity=int(v));G.add_edge(k,int(i),capacity=inf);G.add_edge(k,int(j),capacity=inf)
 value,(A,B)=nx.minimum_cut(G,s,t)
 chosen={j for j in range(n) if j in A}
 objective=sum(int(v) for i,j,v in zip(a,b,w) if i in chosen and j in chosen)-sum(int(c[j]) for j in chosen)
 assert objective==sum(map(int,w))-value
 return chosen,objective
if __name__=='__main__':
 R=np.random.default_rng(642)
 for n in range(2,11):
  a,b=np.triu_indices(n,1)
  for _ in range(15):
   w=R.integers(0,20,len(a));c=R.integers(1,30,n)
   S,z=solve(n,a,b,w,c)
   best=max(sum(int(v) for i,j,v in zip(a,b,w) if mask>>int(i)&1 and mask>>int(j)&1)-sum(int(c[j]) for j in range(n) if mask>>j&1) for mask in range(1<<n))
   assert best==z
 print('135 exact enumeration comparisons passed')
 for n in [10,100,1000,10000]:
  edges=set()
  for i in range(n):
   for j in R.choice(n,min(n,5),False):
    if i!=j:edges.add(tuple(sorted((i,int(j)))))
  a,b=np.asarray(sorted(edges)).T;w=R.integers(0,20,len(a));c=R.integers(1,50,n)
  t=time.perf_counter();S,z=solve(n,a,b,w,c);print(n,len(a),len(S),z,time.perf_counter()-t,flush=True)

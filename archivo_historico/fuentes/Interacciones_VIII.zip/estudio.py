import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='2'
import numpy as np,itertools,math,csv,json
from scipy.stats import hypergeom
rng=np.random.default_rng(20261221)
x=np.load('potencia.npy');L=len(x);split=L//5;end=L*4//5
bad=np.r_[0,np.cumsum(x<0)]
def valid(i,j):
 t=np.arange(i+22,j-60)
 return t[bad[t+61]==bad[t-22]]
tr=valid(0,split);tr=np.sort(rng.choice(tr,len(tr)//10,replace=False))
P=valid(split,end);F=valid(end,L);N=len(P);n=N//100
ix=np.sort(rng.choice(N,n,replace=False));audit=P[ix];un=np.delete(P,ix)
horizons=[1,15,60]
def code(t):
 a=np.zeros(len(t),dtype=np.int64)
 for j in range(22):a=2*a+(x[t-j-1]>1000)
 return a
# The last 10 positions are toggled. Low bits denote oldest readings.
def bits(c):return (2*((c[:,None]>>np.arange(21,-1,-1))&1)-1).astype('i1')
def cols(M,edges):return np.stack([np.prod(M[:,e],axis=1,dtype=np.int8) for e in edges],axis=1)
trees=[((i-1)//2,i) for i in range(1,22)]
dense=list(itertools.combinations(range(22),2))
graphs={'arbol':trees,'ciclo':[(i,(i+1)%22) for i in range(22)],'densa':dense,'triples':dense+list(itertools.combinations(range(12,22),3))+[(i,i+7,i+12) for i in range(10)]}
y=np.column_stack([x[tr+h]-x[tr] for h in horizons])
def fit(edges):
 B=cols(bits(code(tr)),edges).astype(float);b=B-B.mean(0)
 w=np.linalg.solve(b.T@b+1000*np.eye(len(edges)),b.T@(y-y.mean(0)))
 c=y.mean(0)-B.mean(0)@w
 return np.rint(1000*np.vstack([c,w])).astype('i8')
def count_limit(N,n,p,alpha):
 # At most floor(p*(N-n)) unseen rows can exceed the threshold.
 K=math.ceil(p*(N-n)) if p>.5 else math.floor(p*(N-n))+1
 j=int(hypergeom.ppf(alpha,N,K,n))
 while j>=0 and hypergeom.cdf(j,N,K,n)>alpha:j-=1
 assert j>=0 and hypergeom.cdf(j,N,K,n)<=alpha<hypergeom.cdf(j+1,N,K,n)
 return j
# 120 hidden ranges and 12 actual errors. Both tails of each rank are protected.
alpha=.05/264
j=count_limit(N,n,.01,alpha)
# symmetric rank for a lower bound: event too many unseen small scores
jl=count_limit(N,n,.99,alpha)
print('split',len(tr),N,n,len(un),len(F),'ranks',j,jl,flush=True)
rows=[];base=[];models={}
def result(name,h,k,A,U,V):
 a=np.sort(A);hi=a[-j-1];lo=a[jl]
 q=np.partition(U,int(np.ceil(.99*len(U)))-1)[int(np.ceil(.99*len(U)))-1]
 scale=1000 if k==0 else 2000
 rows.append(dict(graph=name,h=h,hidden=k,lower=lo/scale,upper=hi/scale,actual99=q/scale,max_unseen=U.max()/scale,max_sample=A.max()/scale,
  over_unseen=(U>hi).mean(),over_future=(V>hi).mean(),future99=np.quantile(V,.99,method='inverted_cdf')/scale))
def save(file,rows):
 with open(file,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
T=[audit,un,F];codes=[code(t) for t in T]
# Tables are only for the historical contribution. The current wattage is free context.
for name,E in graphs.items():
 edges=[(i,) for i in range(22)]+E;W=fit(edges)
 models[name]=dict(edges=edges,weights=W.tolist())
 d=3 if name=='triples' else 2
 query=np.array([i for i in range(1024) if i.bit_count()<=d])
 # Factorized oracle: rows = fixed first 12 signals, columns = last 10 signals.
 vis=bits(np.arange(4096)<<10);hid=bits(np.arange(1024))
 ve=[tuple(j for j in e if j<12) for e in [()]+edges]
 he=[tuple(j for j in e if j>=12) for e in [()]+edges]
 Z=cols(vis,ve).astype(float);H=cols(hid,he).astype(float)
 ids=np.unique(codes[0]>>10)
 for col,h in enumerate(horizons):
  M=Z*W[:,col]
  obs=np.rint(M[ids]@H[query].T).astype('i8')
  a=np.zeros((len(ids),1024),dtype='i8');a[:,query]=obs
  for b in range(10):
   m=query[(query&(1<<b))!=0];a[:,m]-=a[:,m^(1<<b)]
  for b in range(10):
   r=a.reshape(len(ids),-1,2,1<<b);r[:,:,1,:]+=r[:,:,0,:]
  # Freeze every sample statistic before computing the validation table
  stats=[]
  for k in range(1,11):
   g=np.ptp(a.reshape(len(ids),-1,1<<k),axis=2)
   stats.append(g[np.searchsorted(ids,codes[0]>>10),(codes[0]&1023)>>k])
  full=np.rint(M@H.T).astype('i8')
  assert np.array_equal(a,full[ids])
  vals=[full.ravel()[c] for c in codes]
  errors=[abs(v-1000*(x[t+h]-x[t]).astype('i8')) for t,v in zip(T,vals)]
  result(name,h,0,*errors)
  base.append(dict(graph=name,h=h,contexts=len(ids),queries=len(ids)*len(query),positive=sum(W[23:,col]>0),negative=sum(W[23:,col]<0),mae=errors[-1].mean()/1000,persist=abs(x[F+h]-x[F]).mean()))
  for k in range(1,11):
   g=np.ptp(full.reshape(-1,1<<k),axis=1)
   assert np.array_equal(stats[k-1],g[codes[0]>>k])
   result(name,h,k,stats[k-1],g[codes[1]>>k],g[codes[2]>>k])
  print(name,h,rows[-1],flush=True)
save('resultados.csv',rows);save('modelos.csv',base)
json.dump(models,open('pesos.json','w'))
np.savez_compressed('muestra.npz',train=tr,audit=audit)

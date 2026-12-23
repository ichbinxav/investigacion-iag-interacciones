from retrieval import *
from controller import Selector
from scipy.stats import binomtest
agent=Selector()
rows=pq.read_table('/tmp/wiki.parquet').slice(10576,2000).to_pylist()
out=[]
for i,s in enumerate(rows):
 q,t,d=parts(s); x,bm,lx=features(q,t,d)
 def size(ix):return length(q+'\n'+'\n'.join(d[j] for j in sorted(ix)))
 full=size(range(len(d)));gold=set(s['supporting_facts']['title'])
 cost=[length(a+'\n') for a in d];qcost=length(q+'\n')
 t0=time.perf_counter();js,z=agent.select(q,t,d);t_pair=(time.perf_counter()-t0)*1000
 def choose(sc,cap):
  a=[];c=qcost
  for j in np.argsort(-sc):
   if c+cost[j]<=cap:a.append(int(j));c+=cost[j]
  while a and size(a)>cap:a.pop()
  return a
 budget=size(js)
 for m,a in [('full',range(len(d))),('pair_frozen',js),('bm25_matched',choose(bm,budget)),('lx_matched',choose(lx,budget)),('bm25_half',choose(bm,full//2)),('lx_half',choose(lx,full//2)),('pair_half',choose(z if z is not None else np.ones(len(d)),full//2))]:
  out.append([s['id'],m,size(a),full,int(gold<={t[j] for j in a}),len(a),len(gold),t_pair])
 if i%250==0:print(i,flush=True)
d=pd.DataFrame(out,columns='id method tokens full hit docs ngold pair_ms'.split());d.to_csv('fast_results.csv',index=False)
for m,a in d.groupby('method'):
 n=len(a);h=a.hit.sum();ci=binomtest(h,n).proportion_ci();print(m,n,h,h/n,1-a.tokens.sum()/a.full.sum(),int(a.tokens.sum()),ci)
w=d.pivot(index='id',columns='method',values='hit')
for m in ['bm25_matched','lx_matched','pair_half']:
 v=w.pair_frozen-w[m];a=(v==1).sum();b=(v==-1).sum();print(m,'win',a,'lose',b,'p',binomtest(a,a+b).pvalue)
print('median ms',d[d.method=='full'].pair_ms.median())

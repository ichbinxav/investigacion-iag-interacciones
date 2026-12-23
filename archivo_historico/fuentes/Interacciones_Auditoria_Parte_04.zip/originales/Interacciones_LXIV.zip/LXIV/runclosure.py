import pyarrow.parquet as pq,numpy as np,pandas as pd,math
from sdk import Core,predict
from select62 import calc,prompt,length
from retrieval import parts
from closure64 import chain
C=Core()
def get(s):
 q,t,d=parts(s);g=np.isin(t,s['supporting_facts']['title']);n=len(d)
 if n<2 or n>10 or len(set(t))!=n:return q,t,d,g,None
 x,p,a,b=calc(q,t,d);w=predict(C.pair,p);c=np.array([max(1,length(k)) for k in d])
 z=chain(w,a,b,c)[0];return q,t,d,g,z
def run(domain,source,cal,test):
 p=pq.read_table(source);R=[]
 for s in p.slice(*cal).to_pylist():
  q,t,d,g,z=get(s)
  if z is not None:R.append(min(z[g]))
 h=sorted(R)[max(0,math.floor((len(R)+1)*.005)-1)];print(domain,'cut',h,flush=True)
 with open(domain+'_closure.csv','w') as f:
  f.write('i,tokens,hit,full,docs\n')
  for i,s in enumerate(p.slice(*test).to_pylist(),test[0]):
   q,t,d,g,z=get(s)
   j=list(range(len(d))) if z is None else sorted(set(np.flatnonzero(z>=h).tolist()+np.argsort(-z)[:2].tolist()))
   f.write(f'{i},{length(prompt(q,d,j))},{int(set(np.flatnonzero(g))<=set(j))},{length(prompt(q,d,range(len(d))))},{len(j)}\n')
   if i%250==0:print(domain,i,flush=True);f.flush()
 print(pd.read_csv(domain+'_closure.csv').sum(numeric_only=True),flush=True)
if __name__=='__main__':
 run('wiki','/tmp/wiki.parquet',(4000,750),(7500,2000))
 run('hotpot','/mnt/data/hp4.parquet',(3200,1000),(6200,1205))

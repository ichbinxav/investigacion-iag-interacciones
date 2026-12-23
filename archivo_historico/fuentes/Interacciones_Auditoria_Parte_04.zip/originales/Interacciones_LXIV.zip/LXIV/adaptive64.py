import pyarrow.parquet as pq,numpy as np,pandas as pd,math
from sdk import Core,predict
from retrieval import parts
from select62 import calc,prompt,length
C=Core()
def get(s):
 q,t,d=parts(s);g=np.isin(t,s['supporting_facts']['title']);n=len(d)
 group=int(q.lower().strip().startswith(('is ','are ','was ','were ','did ','do ','does ','which ','who ')))
 if n<2 or n>10 or len(set(t))!=n:return q,t,d,g,group,None
 x,p,a,b=calc(q,t,d);v=predict(C.doc,x);w=predict(C.pair,p);w/=sum(w)
 z=np.bincount(a,w,minlength=n)+np.bincount(b,w,minlength=n)
 m=np.zeros(n);np.maximum.at(m,a,w);np.maximum.at(m,b,w)
 u=np.sqrt(v*z);c=np.array([max(1,length(k)) for k in d])
 vals={'max':m,'marginal':z,'mix':u,'maxmix':np.sqrt(v*m),'maxrel':m/max(m),'margrel':z/max(z),'mixrel':u/max(u),'maxmixrel':np.sqrt(v*m)/max(np.sqrt(v*m)),'maxcost':m/(c/np.median(c))**.3,'mixcost':u/(c/np.median(c))**.3}
 return q,t,d,g,group,vals
def cut(R,grouped):
 keys=next(a[-1].keys() for a in R if a[-1] is not None)
 h={}
 for k in keys:
  for group in ([0,1] if grouped else [-1]):
   x=[min(a[-1][k][a[3]]) for a in R if a[-1] is not None and (group==-1 or a[-2]==group)]
   j=math.floor((len(x)+1)*.005)-1
   h[k,group]=sorted(x)[j] if j>=0 else -np.inf
 return h
def select(a,k,h,grouped):
 q,t,d,g,group,v=a
 if v is None:return list(range(len(d)))
 z=v[k];return sorted(set(np.flatnonzero(z>=h[k,group if grouped else -1]).tolist()+np.argsort(-z)[:2].tolist()))
def total(a,k,h,grouped):
 j=select(a,k,h,grouped);return length(prompt(a[0],a[2],j)),int(set(np.flatnonzero(a[3]))<=set(j))
def run():
 p=pq.read_table('/tmp/wiki.parquet')
 R=[get(s) for s in p.slice(4000,750).to_pylist()];print('tune',flush=True)
 options=[]
 for grouped in [False,True]:
  H=cut(R,grouped)
  for k in set(k for k,g in H):
   a=np.array([total(r,k,H,grouped) for r in R]);options.append((int(a[:,0].sum()),k,grouped,int(a[:,1].sum())))
 options.sort();best=options[0][1:3];print(options,'best',best,flush=True)
 R=[get(s) for s in p.slice(4750,750).to_pylist()];H={b:cut(R,b) for b in [False,True]};print('cal',H,flush=True)
 with open('adaptive_results.csv','w') as f:
  f.write('i,method,tokens,hit,full\n')
  for i,s in enumerate(p.slice(7500,2000).to_pylist(),7500):
   a=get(s);full=length(prompt(a[0],a[2],range(len(a[2]))))
   for _,k,b,_ in options:
    n,g=total(a,k,H[b],b);f.write(f'{i},{k}_{int(b)},{n},{g},{full}\n')
   n,g=total(a,best[0],H[best[1]],best[1]);f.write(f'{i},chosen,{n},{g},{full}\n')
   if i%250==0:print(i,flush=True);f.flush()
 a=pd.read_csv('adaptive_results.csv').groupby('method')[['tokens','hit','full']].sum();a['saving']=1-a.tokens/a.full;print(a.sort_values('tokens'),flush=True)
if __name__=='__main__':run()

"""Enumerate the complete paired empirical bootstrap law of eight windows."""
from analyze11 import sizes,get,labels
import numpy as np,math,itertools,json
from collections import Counter
def compositions(n,k):
 for tup in itertools.combinations_with_replacement(range(k),n):
  yield np.bincount(tup,minlength=k)
def exact(loss,refs,size):
 n=loss.shape[1];m=len(loss);k=len(refs)
 assert n==8 and refs.shape==(k,n) and np.all(np.diff(size)>0)
 counts=np.array(list(compositions(n,n)))
 ways=np.array([math.factorial(n)//math.prod(math.factorial(int(c)) for c in row) for row in counts],dtype=np.int64)
 assert  n**n==ways.sum() and len(counts)==math.comb(2*n-1,n-1)
 def freq(i):
  hist=np.bincount(i,weights=ways,minlength=m+1).astype('int64')
  assert hist.sum()==n**n
  return hist.tolist()
 def quantile(x,level=95):
  ix=np.argsort(x)
  goal=(n**n*level+99)//100
  return float(x[ix[np.searchsorted(ways[ix].cumsum(),goal)]])
 a=counts@loss.T/n;b=counts@refs.T/n
 g=a-b.min(axis=1,keepdims=True)
 z=g<math.log1p(.02)
 smallest=np.where(z.any(1),z.argmax(1),m)
 lowest=a.argmin(1)
 d=a-a.min(1,keepdims=True)
 dx=(size-size.min())/np.ptp(size)
 y=d/np.where(d.max(1,keepdims=True)>0,d.max(1,keepdims=True),1)
 comp=(dx**2+y**2).argmin(1)
 A=loss[:,None]-refs[None]
 sg=A.std(2,ddof=1)/math.sqrt(n)
 gaps=A.mean(2)
 crit=quantile(((gaps-a[:,:,None]+b[:,None,:])/np.where(sg>0,sg,1)).max((1,2)))
 up=np.max(gaps+max(0,crit)*sg,1)
 return dict(classes=len(counts),total=n**n,min_rate=freq(smallest),min_ppl=freq(lowest),balance=freq(comp),critical=crit,upper_pct=(100*np.expm1(up)).tolist())
def study():
 x,refs,_,_=get('main')
 r=exact(x['loss'].reshape(-1,8,128).mean(-1),np.stack(list(refs.values())).reshape(-1,8,128).mean(-1),sizes())
 json.dump(r,open('resampling.json','w'),indent=2)
 for tag in ['min_rate','min_ppl','balance']:
  print(tag,[(j,round(100*t/r['total'],3)) for j,t in zip(labels+['none'],r[tag]) if t])
 print('upper %',r['upper_pct'])
if __name__=='__main__':study()

"""Binary decisions. Float scores must be finite. Costs in one common currency."""
import math,time
from collections import OrderedDict
def cutoff(pairs):
 return max([0.]+[abs(m) for m,bad in pairs if bad])
def answer(margin,tau,long):
 if not math.isfinite(margin) or abs(margin)<=tau:return long(),2
 return int(margin>0),1
def choose(full,short,p_retry,overhead,allowed=False):
 if min(full,short,overhead)<0 or not 0<=p_retry<=1:raise ValueError()
 return 'cascade' if allowed and short+p_retry*full+overhead<full else 'full'
def price(tokens,out,hit,discount,output,overhead=0):
 if not 0<=hit<=tokens or not 0<=discount<=1:raise ValueError()
 return tokens-hit*discount+output*out+overhead
class Memory:
 def __init__(self,n=256,ttl=600):
  self.store=OrderedDict();self.n=n;self.ttl=ttl
 def run(self,tenant,acl,version,model,params,prompt,fn):
  # All fields must be immutable and canonical. Caller guarantees deterministic function and valid permissions.
  k=(tenant,acl,version,model,params,prompt)
  now=time.monotonic();z=self.store.pop(k,None)
  if z and z[0]>now:self.store[k]=z;return z[1],True
  v=fn();self.store[k]=(now+self.ttl,v)
  if len(self.store)>self.n:self.store.popitem(last=False)
  return v,False
if __name__=='__main__':
 m=Memory(); f=lambda:7
 for a,v,hit in [('a',1,False),('a',1,True),('b',1,False),('a',2,False)]:
  assert m.run('org',a,v,'id','greedy','p',f)==(7,hit)
 assert answer(2,2,f)==(7,2) and answer(-3,2,f)==(0,1)
 assert choose(10,4,.5,0,True)=='cascade' and choose(10,4,.6,0,True)=='full'

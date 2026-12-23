"""Cost gate with explicit provider quotes; no quality guarantee."""
from dataclasses import dataclass
import math
@dataclass(frozen=True)
class Quote:
 input:float=2.0
 cached_read:float=.2
 cache_write:float=2.5
 output:float=8.
 def amount(self,n,read=0,write=0,out=0):
  if min(n,read,write,out)<0 or read+write>n:raise ValueError('invalid token accounting')
  return ((n-read-write)*self.input+read*self.cached_read+write*self.cache_write+out*self.output)/1e6
def route(q,full,small,read_full,read_small,selector_cost,approved,margin=0,write_full=0,write_small=0):
 """Compare quotes before generation. Output costs assumed equal; margin covers prediction error."""
 if not approved:return 'full'
 f=q.amount(full,read_full,write_full)
 s=q.amount(small,read_small,write_small)+selector_cost+margin
 return 'small' if s<f else 'full'
if __name__=='__main__':
 import pandas as pd
 a=pd.read_csv('paired.csv');q=Quote();rows=[]
 for hf,hs in [(0,0),(.5,0),(.8,0),(.8,.8),(.95,.95)]:
  for mode in ['full','always_small','gate']:
   cost=0.;correct=0;lost=0;chosen=0;tokens=0
   for r in a.itertuples():
    f=r.tokens0;s=r.tokens1;cf=hf*f;cs=hs*s;sel=r.selector/3600
    use=(mode=='always_small' or (mode=='gate' and route(q,f,s,cf,cs,sel,True)=='small'))
    chosen+=use;correct+=r.EM1 if use else r.EM0;lost+=int(use and r.EM0 and not r.EM1);tokens+=s if use else f
    cost+=q.amount(s,cs,out=r.out1) if use else q.amount(f,cf,out=r.out0)
    if mode!='full':cost+=sel # charged even if gate chooses full
   rows.append(dict(full_cache=hf,small_cache=hs,policy=mode,small=chosen,correct=correct,lost=lost,tokens=tokens,cost=cost))
 df=pd.DataFrame(rows);df['saving']=1-df.cost/df.groupby(['full_cache','small_cache']).cost.transform('first')
 df.to_csv('cache_replay.csv',index=False);print(df.to_string(index=False))
 assert route(q,1000,500,800,0,0,True)=='full'
 assert route(q,1000,500,0,0,0,True)=='small'
 assert route(q,1000,500,0,0,0,False)=='full'
 assert abs(q.amount(100,50,20,10)-(30*2+50*.2+20*2.5+10*8)/1e6)<1e-12

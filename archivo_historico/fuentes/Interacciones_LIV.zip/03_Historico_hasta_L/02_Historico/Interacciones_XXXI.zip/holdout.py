import csv,pandas as pd,numpy as np,matplotlib
from pathlib import Path
from PIL import Image
from experiment import plans,search
from engine import *
def sources():
 p=Path(matplotlib.get_data_path())/'sample_data'
 a=np.asarray(Image.open(p/'grace_hopper.jpg').convert('RGB')).reshape(-1,3)
 yield 'grace_hopper',a[:,1],(a[:,0]>=245)
 df=pd.read_csv(p/'Stocks.csv',comment='#',index_col=0)
 xx=[];yy=[]
 for col in df:
  r=df[col].dropna().pct_change().dropna().to_numpy()
  xx.extend(abs(r[:-1]));yy.extend(abs(r[1:])>=.15)
 yield 'stocks',np.asarray(xx),np.asarray(yy,dtype=int)
with open('holdout.csv','w') as stream:
 wr=csv.writer(stream);wr.writerow(['base','b','pos','binary','count','weighted','verified','bits','volume'])
 for name,x,y in sources():
  score=np.zeros(27)
  for b in range(len(x)//128):
   s=slice(128*b,128*(b+1));xs=x[s];z=sum(int(v)<<i for i,v in enumerate(y[s]))
   pp=plans(xs);j=int(score.argmin()) if b else 14
   costs=[]
   for p in pp:
    seen=set()
    def read(q):seen.add(q);return bool(q&z)
    assert search(read,p)==z
    costs.append(len(seen))
   score+=costs
   order=np.argsort(xs,kind='stable').tolist()
   C=Oracle(simulated(z));W=Oracle(simulated(z))
   assert recover(C,order,'count')==z
   assert recover(W,order,'moment6')==z
   c=W.calls;assert check_signed(W,z,128)
   wr.writerow([name,b,z.bit_count(),costs[j],C.calls,c,W.calls,W.bits,W.volume])

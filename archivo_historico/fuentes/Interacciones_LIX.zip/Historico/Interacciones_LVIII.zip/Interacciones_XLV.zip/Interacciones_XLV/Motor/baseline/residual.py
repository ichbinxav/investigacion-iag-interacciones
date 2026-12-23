import csv,math,numpy as np
from pathlib import Path
from experiment import blocks
from engine import Oracle,simulated,indices,recover
# New measurement: signed weighted integer sum. Every prior is derived from reconstructed labels.
class ResidualOracle:
 def __init__(self,read,z):
  self.read=read;self.z=z;self.calls=0;self.bits=0;self.volume=0;self.types=[0,0,0];self.signed=0;self.weighted_signed=0
 def query(self,ix,kind,weights=None):
  if kind==0:raise ValueError('OR residual not supported')
  ws=[1]*len(ix) if kind==1 else weights
  xw=[-w if self.z>>i&1 else w for i,w in zip(ix,ws)]
  # Test value on the ORIGINAL vector. d_i = z_i + (1-2z_i)x_i.
  b=sum(w for i,w in zip(ix,ws) if self.z>>i&1)
  v=self.read(ix,kind if min(xw)>=0 else 4,xw)+b
  self.calls+=1;self.bits+=sum(ws).bit_length();self.volume+=len(ix);self.types[kind]+=1
  if min(xw)<0:self.signed+=1;self.weighted_signed+=int(kind==2)
  if not 0<=v<=sum(ws):raise ValueError('out of range')
  return v
 def stats(self):return (self.calls,self.bits,self.volume,*self.types)
def real_read(y):
 def r(ix,kind,w):
  if kind==0:return int(any(y>>i&1 for i in ix))
  if kind==1:return sum(y>>i&1 for i in ix)
  return sum(a*(y>>i&1)for i,a in zip(ix,w))
 return r
class Predictor:
 def __init__(self):
  self.prev=0;self.counts=np.ones((8,2));self.sorted_x=[];self.sorted_y=[]
  self.freq=np.ones((128,2));self.N=0
 def candidates(self,x):
  s=np.argsort(x,kind='stable').tolist()
  rank=sum(1<<j for i,j in enumerate(s)if self.counts[i//16,1]>self.counts[i//16,0])
  freq=sum(1<<i for i in range(128)if self.freq[i,1]>self.freq[i,0])
  # Data-driven threshold fit on past blocks. Use up to 32 blocks.
  cut=0
  if self.sorted_x:
   a=np.concatenate(self.sorted_x);b=np.concatenate(self.sorted_y);j=np.argsort(a,kind='stable');a=a[j];b=b[j]
   # Find the best threshold in both directions, including constant predictor.
   good=np.where(a[:-1]!=a[1:])[0]+1
   points=np.r_[0,good,len(a)]
   cs=np.r_[0,np.cumsum(b)];total=int(cs[-1])
   lows=points+total-2*cs[points];highs=len(a)-lows
   k=int(np.argmin(np.r_[lows,highs]));left=k<len(points);p=points[k%len(points)]
   if p==0:cut=0 if left else (1<<128)-1
   elif p==len(a):cut=(1<<128)-1 if left else 0
   else:
    value=a[p];cut=sum(1<<i for i,v in enumerate(x) if (v<value)==left)
  return [0,self.prev,rank,freq,cut]
 def learn(self,x,z):
  s=np.argsort(x,kind='stable').tolist()
  self.counts*=.98;self.freq*=.98
  for i,j in enumerate(s):self.counts[i//16,int(z>>j&1)]+=1
  for i in range(128):self.freq[i,int(z>>i&1)]+=1
  self.sorted_x.append(np.asarray(x));self.sorted_y.append(np.asarray([int(z>>i&1)for i in range(128)]))
  self.sorted_x=self.sorted_x[-32:];self.sorted_y=self.sorted_y[-32:]
  self.prev=z;self.N+=1

def main():
 with open('residual.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow(['base','b','pos','predictor','residual','calls','bits','volume','or','count','weighted','signed','weighted_signed'])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   pred=Predictor();scores=np.zeros(5)
   for b,x,y in blocks(f):
    order=np.argsort(x,kind='stable').tolist();cand=pred.candidates(x)
    j=int(np.argmin(scores));O=ResidualOracle(real_read(y),cand[j]);z=recover(O,order,'moment6')^cand[j]
    assert z==y,(f,b,j)
    wr.writerow([f.stem,b,z.bit_count(),j,(z^cand[j]).bit_count(),*O.stats(),O.signed,O.weighted_signed])
    # only recovered labels used for learning. Measure hypothetical costs on reconstructed data.
    for k,m in enumerate(cand):
     R=ResidualOracle(real_read(z),m);assert recover(R,order,'moment6')^m==z
     scores[k]=.95*scores[k]+R.calls
    pred.learn(x,z)
   stream.flush();print(f.stem,flush=True)
if __name__=='__main__':main()

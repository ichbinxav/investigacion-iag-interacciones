import csv,math,numpy as np
from pathlib import Path
from experiment import blocks
from engine import *
from bench import tariffs
def build(tariff,weighted=True):
 o,q,w,bit,v=tariff
 def price(kind,n,maxval):
  return (q if kind==1 else w)+bit*maxval.bit_length()+v*n
 V={};A={}
 for n in range(1,129):
  for c in range(n//2+1):
   if c==0:V[n,c]=0;A[n,c]=('end',0);continue
   opts=[]
   if weighted:
    opts.append((sum(price(2,n,sum(pow(i+1,r,P) for i in range(n)))for r in range(1,c+1)),('moment',c)))
    sizes=[min(8,n-1-i) for i in range(0,n-1,8)]
    opts.append((sum(price(2,h,(1<<h)-1)for h in sizes),('pack',0)))
   for j in sorted({i for i in [1,2,4,8,n//4,n//3,n//2] if 0<i<n}):
    worst=max(V[j,min(a,j-a)]+V[n-j,min(c-a,n-j-c+a)] for a in range(max(0,c-n+j),min(j,c)+1))
    opts.append((price(1,j,j)+worst,('split',j)))
   V[n,c],A[n,c]=min(opts)
 return A,V
def solve(O,order,actions):
 def rec(a,c):
  n=len(a)
  if not c:return 0
  if c==n:return sum(1<<j for j in a)
  t=min(c,n-c);action,j=actions[n,t]
  if action=='pack':
   z=0
   for i in range(0,n-1,8):
    b=a[i:min(n-1,i+8)];u=O.query(b,2,[1<<k for k in range(len(b))])
    z|=sum(1<<idx for k,idx in enumerate(b) if u>>k&1)
   need=c-z.bit_count()
   if need not in (0,1):raise ValueError('inconsistent pack')
   return z|(need<<a[-1])
  if action=='moment':
   es=[1];powers=[]
   for r in range(1,t+1):
    w=[pow(i+1,r,P)for i in range(n)];v=O.query(a,2,w)
    powers.append((v if c==t else sum(w)-v)%P)
    es.append(sum((-1)**(u-1)*es[r-u]*powers[u-1]for u in range(1,r+1))*pow(r,-1,P)%P)
   roots=[]
   for i in range(n):
    v=1
    for u in range(1,t+1):v=(v*(i+1)+(-1)**u*es[u])%P
    if not v:roots.append(a[i])
   if len(roots)!=t:raise ValueError('inconsistent moments')
   z=sum(1<<i for i in roots);return z if c==t else sum(1<<i for i in a)^z
  l=O.query(a[:j],1)
  if not max(0,c-n+j)<=l<=min(j,c):raise ValueError('inconsistent count')
  return rec(a[:j],l)|rec(a[j:],c-l)
 return rec(order,O.query(order,1))
def main():
 actions=[build(t,w)[0]for t in tariffs for w in [True,False]]
 with open('dynamic.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow(['base','b','pos','method','calls','bits','volume','or','count','weighted'])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   for b,x,y in blocks(f):
    r=list(range(128));s=np.argsort(x,kind='stable').tolist()
    for j,(A,o) in enumerate([(A,o)for A in actions for o in [r,s]]):
     O=Oracle(simulated(y));z=solve(O,o,A);assert z==y
     wr.writerow([f.stem,b,y.bit_count(),28+j,*O.stats()])
   stream.flush()
if __name__=='__main__':main()

import numpy as np,csv,random
from pathlib import Path
def blocks(f):
 d=np.load(f);x=d['x'];y=d['y'];s=int(d['split'].item());L=(len(y)-s)//128
 for b in np.linspace(0,L-1,min(L,120 if f.parent.name=='datos' else L),dtype=int):
  sl=slice(s+128*b,s+128*(b+1))
  yield b,x[sl],sum(int(t)<<i for i,t in enumerate(y[sl]))
ALL=(1<<128)-1
def plans(x):
 r=list(range(128));s=np.argsort(x,kind='stable').tolist()
 return [(r,1,0)]+[(o,2**p,0) for o in (r,s) for p in range(1,8)]+[(o,128,t) for o in (r,s,r[::-1],s[::-1]) for t in (1,2,3)]
def search(read,plan):
 o,h,t=plan
 def rec(a,known=False):
  if not known and not read(sum(1<<i for i in a)):return 0
  if len(a)==1:return 1<<a[0]
  j=len(a)//2
  left=rec(a[:j])
  return left|rec(a[j:],not left)
 if t==0:return sum(rec(o[i:i+h])for i in range(0,len(o),h))
 # Probe suffix isolates runs, or switch to individual tests in dense tails
 out=0
 if t==1:
  while o and read(1<<o[-1]):out|=1<<o[-1];o=o[:-1]
  return out|rec(o[:-1]) if len(o)>1 else out
 def tree(a,known=False):
  if not known and not read(sum(1<<i for i in a)):return 0
  if len(a)==1:return 1<<a[0]
  j=len(a)//2
  left=tree(a[:j])
  if t==2 and left.bit_count()*2>=j:
   return left|sum(1<<i for i in a[j:] if read(1<<i))
  if t==3 and left and read(1<<a[j]):
   part=left|(1<<a[j]);j+=1
   while j<len(a) and read(1<<a[j]):part|=1<<a[j];j+=1
   return part|tree(a[j+1:]) if j+1<len(a) else part
  return left|tree(a[j:],not left)
 return tree(o)
def protect(read,plan,e):
 while True:
  z=search(read,plan)
  if e==0:return z
  tests=([ALL^z] if z!=ALL else [])+[1<<i for i in range(128) if z>>i&1]
  if all(read(q)==bool(q&z) for _ in range(e) for q in tests):return z
  e-=1
def simulate(y,p,e=0,flips=(),rate=0,rng=None,reps=1):
 c=v=0
 def read(q):
  nonlocal c,v
  assert q
  pos=0
  for _ in range(reps):
   c+=1;v+=q.bit_count()
   pos+=bool(q&y) ^ ((c in flips) or (rate>0 and rng.random()<rate))
  return pos>reps//2
 z=protect(read,p,e)
 return z,c,v
def main():
 with open('results.csv','w') as stream:
  wr=csv.writer(stream);wr.writerow('base b pos old plan calls volume robust1 vol1 robust2 fixed best'.split())
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   score=[0]*27
   for b,x,y in blocks(f):
    ps=plans(x);old=min(range(15),key=score.__getitem__)
    j=min(range(27),key=lambda i:(score[i],i!=14,i))
    z,c,v=simulate(y,ps[j]); assert z==y
    costs=[simulate(z,p)[1]for p in ps]
    score=[s+t for s,t in zip(score,costs)]
    a,r,w=simulate(y,ps[j],1);u,h,_=simulate(y,ps[j],2);assert a==u==y
    wr.writerow([f.stem,b,y.bit_count(),costs[old],j,c,v,r,w,h,costs[14],min(costs)])
   stream.flush();print(f.stem,flush=True)
if __name__=='__main__':main()

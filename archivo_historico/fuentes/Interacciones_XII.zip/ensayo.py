import numpy as np,zipfile,csv,io,functools
with zipfile.ZipFile("bikeX.zip") as f:
 b=list(csv.DictReader(io.TextIOWrapper(f.open("hour.csv"))))
x,z,y=[np.array([int(r[k]) for r in b]) for k in ['registered','casual','cnt']]
print('bike',len(y),[(a,d) for a in range(-3,4) for d in range(-3,4) if np.array_equal(a*x[:100]+d*z[:100],y[:100])],sum(x+z!=y),sum(x+z!=z+x))
A=np.load('estaciones.npz')
for name in A.files:
 h,s,d,y=A[name].astype('i8').T
 p=h*s
 w=d+200
 print(name,len(y),'symmetry',sum(h*s!=s*h),'outside .02',sum(abs(p-y*10000)>20000))
 for t,r in [(2200,1899),(2400,2039),(2500,2105)]:
  target=y>=t
  raw=p>=t*10000
  dew=d>=r
  ask=(raw!=dew)|(abs(p-t*10000)<=20000)|(abs(d-r)<=2)
  print(t,int(target.sum()),'miss raw dew',sum(target&~raw),sum(target&~dew),'ask, errors',sum(ask),sum(~ask&(target!=raw)))
  H=np.array([a>=v+j*k for a,v,k in [(p,t*10000,10000),(d,r,1)] for j in [-4,-2,-1,0,1,2,4]])
  H=H[np.unique(np.packbits(H,axis=1).view("V"+str((len(y)+7)//8)).ravel(),return_index=True)[1]]
  n=len(H)
  codes=(1<<np.arange(n))@H
  patterns,ids=np.unique(codes,return_index=True)
  full=(1<<n)-1
  @functools.lru_cache(None)
  def solve(m):
   if m.bit_count()==1:return (0,-1)
   return min((1+max(solve(m&int(v))[0],solve(m&~int(v))[0]),int(i)) for v,i in zip(patterns,ids) if 0<(m&int(v))<m)
  depth=solve(full)[0]
  for j in range(n):
   m=full
   while m.bit_count()>1:
    i=solve(m)[1];m&=int(codes[i]) if H[j,i] else ~int(codes[i])
   assert m==1<<j
  m=full;count=0
  while m.bit_count()>1:
   i=solve(m)[1];m&=int(codes[i]) if target[i] else ~int(codes[i]);count+=1
  pred=H[m.bit_length()-1]
  print('laws depth path minerrors fp fn',n,depth,count,(H!=target).sum(1).min(),sum(pred&~target),sum(~pred&target))
  # Free labels inside band, projected candidates elsewhere
  G=np.packbits(H[:,~ask],axis=1)
  un=np.unique(np.ascontiguousarray(G).view("V"+str(G.shape[1])).ravel(),return_index=True)[1]
  patterns,sub=np.unique(codes[~ask],return_index=True);ids=np.flatnonzero(~ask)[sub]
  solve.cache_clear()
  m=sum(1<<int(j) for j in un)
  extra=solve(m)[0]
  best=(H[:,~ask]!=target[~ask]).sum(1).min()
  print('free zone, remaining patterns, depth outside, minimum total, unexplained',int(ask.sum()),len(un),extra,int(ask.sum())+extra,best)
  queries=int(ask.sum())
  while m.bit_count()>1:
   i=solve(m)[1];assert not ask[i]
   m&=int(codes[i]) if target[i] else ~int(codes[i]);queries+=1
  answer=H[m.bit_length()-1].copy();answer[ask]=target[ask]
  assert np.array_equal(answer,target)
  print('actual queries',queries)

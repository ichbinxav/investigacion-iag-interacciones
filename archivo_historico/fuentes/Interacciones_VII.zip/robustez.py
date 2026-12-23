from estudio import optimize,mid
import json,numpy as np,itertools
D=json.load(open('datos.json'))
for d in D['models']:
 v=np.array(d['errors']);k=d['cases'][4]['k']
 # For integer micro-kW coefficients, strict rejection on k-1
 r=int(min(100000-v[k],v[k-1]-100001))
 print('h, certified L1, k, upper, lower',d['h'],r,k,v[k]+r,v[k-1]-r)
rng=np.random.default_rng(360);n=9
X=np.array([[1]+list(z) for z in itertools.product([-1,1],repeat=n)])
def brute(y):
 widths=np.full(n+1,10**9)
 for m in range(1<<n):
  I=m&np.arange(1<<n)
  a=np.full(len(y),10**9);b=-a
  np.minimum.at(a,I,y);np.maximum.at(b,I,y)
  widths[m.bit_count()]=min(widths[m.bit_count()],max(b-a)/2)
 return widths
checked=0
for i in range(80):
 w=rng.integers(-100,101,n)
 V,path=optimize(w);y=(X[:,1:]*X[:,:-1])@w
 # Chords at distance two, all absent from the simplified model
 z=y+(X[:,1:-2]*X[:,3:])@rng.choice([-1,1],n-2)
 R=n-2;ref=brute(z)
 assert (abs(ref-V)<=R).all()
 for k in range(1,n+1):
  tol=V[k]+R
  if V[k-1]-R>tol:
   assert np.flatnonzero(ref<=tol)[0]==k
   assert abs(z-mid(w,path(k),X)).max()<=tol
   checked+=1
print('additional tests',80,'certified thresholds',checked)

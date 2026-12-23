"""One additional exception, fixed ranking. Cost excludes root count inside recursion."""
import numpy as np,csv,itertools
from functools import lru_cache
from plan import inspect
NEG=-10**14
F=64
@lru_cache(None)
def isolated(n,B):
 if n<=B:return n-1
 return F+max(isolated(n//2,B),isolated(n-n//2,B))
def fit(y,B):
 n=len(y);k=int(y.sum())
 if not k:return 0,isolated(n,B)
 if k==n:return 0,NEG
 if n<=B:
  a=y if 2*k<=n else y[::-1]
  pos=np.flatnonzero(a!=a[-1])
  base=int(pos[-1])+1
  if k==n-1:return base,0
  z=y if 2*(k+1)<=n else y[::-1]
  worst=min(n-1,int(np.flatnonzero(z==0)[-1])+1)
  return base,worst
 a,b=fit(y[:n//2],B);c,d=fit(y[n//2:],B)
 return F+a+c,F+max(b+c,d+a)
def run(y,B):
 # Only the two callbacks read raw values. Classification checked afterwards.
 ans=np.full(len(y),-1,dtype='i1')
 calls=[0,0]
 def count(i,j):
  calls[0]+=1
  return int(y[i:j].sum())
 def single(i):
  calls[1]+=1;return y[i]
 def visit(i,j,k):
  n=j-i
  if k in (0,n):ans[i:j]=int(k==n);return
  if n<=B:
   ans[i:j]=inspect(n,k,lambda r:single(i+r))[0];return
  m=i+n//2;l=count(i,m)
  visit(i,m,l);visit(m,j,k-l)
 visit(0,len(y),count(0,len(y)))
 assert np.array_equal(ans,y)
 return [*calls,F*calls[0]+calls[1]]
def check():
 num=0
 for n in range(1,11):
  for bits in itertools.product((0,1),repeat=n):
   y=np.array(bits,dtype='i1')
   for B in (1,3,6,12):
    a,b=fit(y,B)
    assert a+F==run(y,B)[2]
    worst=a
    for i in np.flatnonzero(y==0):
     z=y.copy();z[i]=1;worst=max(worst,run(z,B)[2]-F)
    assert max(a,b)==worst
    num+=1
 print('Exhaustive single-insertion tests',num,flush=True)
def experiment():
 data=np.load('ordenes.npz')
 with open('robusto.csv','w') as f,open('riesgo.csv','w') as g:
  w=csv.writer(f);u=csv.writer(g)
  w.writerow('series B labels positives counts individual cost upper1 plus_last_cost inverted_cost native_cost fixed128_cost empirical_B empirical_cost'.split())
  u.writerow('series B base upper1'.split())
  for key in data.files:
   if key[0]=='v' and not key.startswith('vuelos'):continue
   v=data['v'+key];orig,test=data[key]
   opts=[]
   for B in [16,32,64,128,256,512,1024,2048,8192,32768,10**7]:
    a,b=fit(v,B);opt=(max(a,b)+F,a+F,B)
    opts.append(opt)
    u.writerow([key,B,a+F,max(a,b)+F])
   B=min(opts)[2];emp=min(opts,key=lambda x:x[1])[2]
   plus=test.copy();plus[-1]=1
   r=run(test,B);a,b=fit(test,B)
   assert r[-1]==a+F
   top=max(a,b)+F;added=run(plus,B)[-1];assert added<=top
   row=[key,B,len(test),int(test.sum()),*r,top,added,run(test[::-1],B)[-1],run(orig,B)[-1],run(test,128)[-1],emp,run(test,emp)[-1]]
   w.writerow(row);print(row,flush=True)
if __name__=='__main__':check();experiment()


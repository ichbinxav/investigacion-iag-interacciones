import math
import numpy as np
P=131
def indices(mask):
 while mask:
  b=mask&-mask;yield b.bit_length()-1;mask^=b

class Oracle:
 def __init__(self,read):
  self.read=read;self.calls=0;self.bits=0;self.volume=0;self.types=[0,0,0,0]
 def query(self,ix,kind,weights=None):
  if not ix:raise ValueError('empty')
  v=self.read(ix,kind,weights)
  self.calls+=1;self.volume+=len(ix);self.types[kind]+=1
  if kind==3:
   mx=len(ix);lo=-sum(w<0 for w in weights);hi=sum(w>0 for w in weights)
  else:mx=1 if kind==0 else len(ix) if kind==1 else sum(weights);lo=0;hi=mx
  self.bits+=mx.bit_length()
  if not lo<=v<=hi:raise ValueError('outside range')
  return v
 def stats(self):return (self.calls,self.bits,self.volume,*self.types[:3])

def recover(O,order,mode,cap=128,prob=None):
 def count(a):return O.query(a,1)
 def pack(a):
  z=O.query(a,2,[1<<i for i in range(len(a))])
  return sum(1<<j for i,j in enumerate(a) if z>>i&1)
 def split(a,c):
  if c==0:return 0
  if c==len(a):return sum(1<<i for i in a)
  n=len(a)
  if mode=='pack' and n<=8:return pack(a)
  t=min(c,n-c)
  if mode.startswith('moment') and t<=int(mode[6:]):
   # Newton identities for the rarer class in F_131
   powers=[]
   for r in range(1,t+1):
    w=[pow(i+1,r,P) for i in range(n)]
    s=O.query(a,2,w)
    powers.append((s if c==t else sum(w)-s)%P)
   es=[1]
   for j in range(1,t+1):
    es.append(sum((-1)**(r-1)*es[j-r]*powers[r-1] for r in range(1,j+1))*pow(j,-1,P)%P)
   roots=[]
   for i in range(n):
    v=1
    for j in range(1,t+1):v=(v*(i+1)+(-1)**j*es[j])%P
    if not v:roots.append(a[i])
   if len(roots)!=t:raise ValueError('inconsistent moments')
   m=sum(1<<i for i in roots)
   return m if c==t else sum(1<<i for i in a)^m
  j=n//2
  if prob is not None:
   p=[prob[i] if c<=n/2 else 1-prob[i] for i in a]
   if mode=='bayes':
    t=min(c,n-c)
    # Under an independent Bernoulli prior, conditional on total t.
    f=[np.r_[1.,np.zeros(t)]];g=[f[0]]
    def add(d,p):
     a=d*(1-p);a[1:]+=d[:-1]*p
     # scale to prevent underflow in very unlikely totals
     return a/max(a.max(),1e-300)
    for i in range(n):
     f.append(add(f[-1],p[i]));g.append(add(g[-1],p[n-1-i]))
    def entropy(i):
     v=f[i]*g[n-i][::-1];s=v.sum()
     if s<=0:return -1
     v=v[v>0]/s
     return -float(np.dot(v,np.log2(v)))
    j=max(range(1,n),key=lambda i:(entropy(i),-abs(i-n/2)))
   else:
    s=sum(p);acc=0
    j=min(range(1,n),key=lambda i:abs(sum(p[:i])-s/2))
    j=max(n//4,min(n-n//4,j))
  v=count(a[:j])
  if not max(0,c-(n-j))<=v<=min(c,j):raise ValueError('inconsistent counts')
  return split(a[:j],v)|split(a[j:],c-v)
 z=0
 for i in range(0,len(order),cap):
  a=order[i:i+cap]
  if mode=='pack' and len(a)<=8:z|=pack(a)
  else:z|=split(a,count(a))
 return z

def check_count(O,z,n,B=128,e=0):
 # Separate pure-sign pools; e+1 concordant observations per bit.
 for sign in (False,True):
  a=[i for i in range(n) if bool(z>>i&1)==sign]
  for j in range(0,len(a),B):
   b=a[j:j+B]
   for _ in range(e+1):
    if O.query(b,1)!=len(b)*sign:return False
 return True

def check_signed(O,z,n,B=128,e=0):
 for j in range(0,n,B):
  a=list(range(j,min(n,j+B)))
  for _ in range(e+1):
   if O.query(a,3,[1 if z>>i&1 else -1 for i in a]) != sum(bool(z>>i&1) for i in a):return False
 return True

def simulated(y):
 def read(a,k,w):
  if k==0:return int(any(y>>i&1 for i in a))
  if k==1:return sum(y>>i&1 for i in a)
  return sum(v*(y>>i&1) for i,v in zip(a,w))
 return read

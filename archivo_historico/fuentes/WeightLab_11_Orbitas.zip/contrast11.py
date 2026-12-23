"""Diagnostic crossover between the output table and all preceding operations."""
from common import *
from gemm11 import dot
from reader11 import read_tiny
from autovalidate import chosen
def measure(x,y,raw):
 n=len(x);mx=np.full((n,N),-np.inf);den=np.zeros_like(mx);hit=np.full_like(mx,np.nan)
 for j in range(19):
  s=j*8192
  h=bf(np.memmap(src/f'H{j}','<u2','r').reshape(-1,D)) if raw else e8.recover((out/f'H{j}.e8').read_bytes(),(min(V-s,8192),D))
  sel=np.where((y>=s)&(y<s+len(h)))[0]
  for i in range(n):
   z=dot(x[i],h.T)
   hit[i,sel]=z[sel,y[sel]-s]
   now=z.max(1);m=np.maximum(mx[i],now)
   z-=now[:,None];np.exp(z,out=z)
   den[i]=den[i]*np.exp(mx[i]-m)+z.sum(1,dtype='d')*np.exp(now-m)
   mx[i]=m
   del z
  del h
 ans=mx-hit+np.log(den)
 assert np.isfinite(ans).all()
 return ans
def run():
 z=sorted(set(chosen())|{0,15})
 y=ids[6:,1:].ravel()
 w=read_tiny(out,27)['model.norm.weight']
 a=norm(np.load(R/'bf27.npy')[M:],w,1e-6)
 with np.load(R/'main.npz') as s:
  assert int(s['l'])==27 and list(s['candidates'])==list(range(16))
  t=s['x'][z]
 for i in range(len(t)):t[i]=norm(t[i],w,1e-6)
 l01=measure(a[None],y,False)[0]
 l10=measure(t,y,True)
 np.savez('cross.npz',labels=y,indices=z,l01=l01,l10=l10)
if __name__=='__main__':run()

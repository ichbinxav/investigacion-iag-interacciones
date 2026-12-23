from trellis import encode,decode
import numpy as np
patterns=np.vstack([np.ones(128),np.random.default_rng(2401).choice([-1,1],(255,128))]).astype('f')
def decode25(o,b,n):
 x=o.copy();u=x[:,:2].copy().view('<u2').ravel()
 mask=n//2-1;idx=(u>>15)*(n//2)+(u&mask)
 x[:,:2]=(u&(32767-mask)).astype('<u2').view('u1').reshape(-1,2)
 return decode(x,b)*patterns[idx]
def scan(w,sc,ac,b,counts):
 best={n:np.full(w.size//128,np.inf) for n in counts};out={}
 for i,s in enumerate(patterns[:max(counts)]):
  _,o=encode((w*sc).reshape(-1,128)*s,b)
  u=o[:,:2].copy().view('<u2').ravel()
  for n in counts:
   if i>=n:continue
   mask=n//2-1
   o[:,:2]=((u&(32767-mask))|(i&mask)|((i//(n//2))<<15)).astype('<u2').view('u1').reshape(-1,2)
   v=decode25(o,b,n).reshape(w.shape)/sc
   err=(v-w).reshape(len(w),28,128)
   c=err.transpose(1,0,2)@ac.reshape(len(ac),28,128).transpose(1,2,0)
   cost=np.sum(c*c,axis=2).T.ravel()
   take=cost<best[n];best[n][take]=cost[take]
   if i==0:out[n]=o.copy()
   out[n][take]=o[take]
 return out

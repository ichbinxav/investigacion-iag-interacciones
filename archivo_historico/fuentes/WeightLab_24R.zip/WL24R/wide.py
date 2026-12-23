import numpy as np
from codec import encode,decode
signs=np.vstack([np.ones(128),np.random.default_rng(2401).choice([-1,1],(15,128))]).astype('f')
def unpack(o,b):
 x=o.copy();u=x[:,:2].copy().view('<u2').ravel()
 idx=(u>>15)*8+(u&7);x[:,:2]=(u&32760).astype('<u2').view('u1').reshape(-1,2)
 return decode(x,b)*signs[idx]
def choose(w,sc,ac,b):
 allc=[];cost=[]
 for idx,s in enumerate(signs):
  _,o=encode((w*sc).reshape(-1,128)*s,b)
  u=o[:,:2].copy().view('<u2').ravel()
  o[:,:2]=((u&32760)|(idx%8)|((idx//8)<<15)).astype('<u2').view('u1').reshape(-1,2)
  v=unpack(o,b).reshape(w.shape)/sc
  err=(v-w).reshape(len(w),28,128)
  c=err.transpose(1,0,2)@ac.reshape(len(ac),28,128).transpose(1,2,0)
  cost.append(np.sum(c*c,axis=2).T.ravel());allc.append(o)
 k=np.argmin(cost,axis=0);o=np.stack(allc)[k,np.arange(len(k))]
 return o,unpack(o,b).reshape(w.shape)/sc

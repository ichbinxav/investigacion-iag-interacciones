from globalfit import *
from qcore import Qwen
s=Qwen();cs=readcs('q_trust.npz',28)
for name,a in [('train',np.load('cal7.npy')[:,:65]),('test',np.load('test7.npy')[::3])]:
 x=s.embed(a)
 for i in range(24):
  x=apply(s.block(x,i),cs[i]);print(name,i,flush=True)
 np.save(name+'11.npy',x)

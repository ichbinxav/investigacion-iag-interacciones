from fast import *
from pathlib import Path
from scipy.special import softmax
Y=np.load('train.npy')[:,1:].ravel()
def hashset(a,k):return {tuple(r[i:i+k]) for r in a for i in range(len(r)-k+1)}
def get_teacher():
 t=np.load('s27.npz')['x'][0,:216]
 return norm(t,np.load('norm.npy'),1e-6)
def teacher():
 x=get_teacher()
 Z=np.empty((216,152064),'f')
 err=np.zeros(D)
 for j in range(19):
  h=np.memmap('H'+str(j),'<u2','r').reshape(-1,D)
  for i in range(0,len(h),2048):
   w=bf(h[i:i+2048]);a=j*8192+i
   Z[:,a:a+len(w)]=x@w.T
   err+=((quant(w,3)-w)**2).sum(0)
 score=(x*x).mean(0)*err
 ix=np.argsort(-score)[:40];np.save('cols.npy',ix.astype('u2'))
 print('energy fraction',score[ix].sum()/score.sum())
 # retain 128 most probable words, normalize on retained support for distillation
 top=np.argpartition(-Z,128,axis=1)[:,:128];u=np.take_along_axis(softmax(Z,axis=1),top,axis=1)
 print('teacher mass',u.sum(1).mean())
 np.savez('soft.npz',top=top.astype('i'),p=u/u.sum(1,keepdims=True))
if __name__=='__main__':
 t=np.load('train.npy')
 print('token positions',len(Y),'unique sequences',len(set(map(tuple,t))),'common 8-grams',len(hashset(t,8)&hashset(ids[-6:],8)))
 teacher()

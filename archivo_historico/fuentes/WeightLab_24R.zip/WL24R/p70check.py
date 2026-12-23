# Copy into WeightLab_Cancelacion extracted root after setup.sh
import numpy as np,sys,os
from scipy.special import logsumexp
from model import Model
def evalset(m,ds,temps):
 losses=[];correct=[]
 for ids in np.array_split(np.load(ds+'.npy'),2 if ds=='dev' else 9):
  x=m.hidden(ids);y=ids[:,1:].ravel()
  if hasattr(m,'mapping'):y=m.mapping[y]
  z=np.empty((len(x),50304),'f')
  for i,w in m.stream('embed_out.weight'):z[:,i:i+len(w)]=x@w.T
  assert i+len(w)==50304
  correct.extend(z.argmax(1)==y)
  z-=z[np.arange(len(y)),y,None]
  losses.append([logsumexp(z*t,1).reshape(len(ids),-1).mean(1) for t in temps])
 return np.concatenate(losses,axis=1),np.mean(correct)
for mode in ['g4','safe','negative']:
 if mode=='negative':
  os.chdir('improved');sys.path.insert(0,os.getcwd());from apply6 import Chosen
  m=Chosen(mode);os.chdir('..')
 else:m=Model(70,mode)
 ts=np.arange(75,126,5)/100
 a,_=evalset(m,'dev',ts);t=ts[a.mean(1).argmin()]
 b,c=evalset(m,'hold',[1,t]);print(mode,m.total,m.bytes*8/m.total,t,np.exp(b.mean(1)),c,flush=True)
 np.save('p70_'+mode+'.npy',b)

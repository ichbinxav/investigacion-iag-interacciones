from model import *
from apply6 import Chosen
from pathlib import Path
import time
def cache(m):
 c={k:list(m.stream(k)) for k in m.idx}
 m.stream=lambda k:iter(c[k])
 return m
def score(m,name,ds):
 t=time.monotonic();ids=np.load(ds+'.npy')
 loss=[];pred=[];head=np.vstack([w for i,w in m.stream('embed_out.weight')])
 if hasattr(m,'mapping'):head=head[m.mapping]
 for batch in np.array_split(ids,max(1,len(ids)//4)):
  x=m.hidden(batch);y=batch[:,1:].ravel()
  for a in range(0,len(x),256):
   r=x[a:a+256]@head.T
   loss.extend(logsumexp(r,1)-r[np.arange(len(r)),y[a:a+256]])
   pred.extend(r.argmax(1))
 loss=np.array(loss).reshape(len(ids),-1).mean(1)
 np.savez(name+'_'+ds+'.npz',loss=loss,pred=pred,target=ids[:,1:].ravel())
 val=float(np.exp(loss.mean()));print(name,ds,m.bytes,m.bytes*8/m.total,val,np.mean(pred==ids[:,1:].ravel()),time.monotonic()-t,flush=True)
 return val
if __name__=='__main__':
 for name in ('fp','safe','negative'):
  m=cache(Chosen(name) if name=='negative' else Model(70,name))
  x=m.hidden(np.load('cal.npy'));np.save(name+'_hidden.npy',x)
  for ds in ('dev','hold'):score(m,name,ds)

"""Fit output corrections with groupwise iterative proportional fitting.
No change to the original payload, one float32 intercept for every 1024 output rows.
"""
from model import *
def mass(m,ids):
 x=m.hidden(ids);y=ids[:,1:].ravel()
 if hasattr(m,'mapping'):y=m.mapping[y]
 logits=[];maxima=[];hit=[];truth=np.zeros(len(y))
 for i,w in m.stream('embed_out.weight'):
  r=x@w.T;logits.append(logsumexp(r,1));sel=(y>=i)&(y<i+len(w));truth[sel]=r[sel,y[sel]-i]
  maxima.append(r.max(1));hit.append((r.argmax(1)+i)==y)
 return np.array(logits).T.astype(float),truth,y//1024,np.array(maxima).T,np.array(hit).T
def calibrate(num,mode):
 ids=np.load('cal.npy')[:4];m=Model(num,mode);x=m.hidden(ids)
 raw=Model(num,'fp')
 order=np.argsort(m.mapping) if hasattr(m,'mapping') else np.arange(50304)
 mmap=np.memmap(raw.path,offset=raw.idx['embed_out.weight'][0][2],dtype='<f2',mode='r',shape=(50304,raw.dim))
 a=[];b=[]
 for i,w in m.stream('embed_out.weight'):
  v=mmap[order[i:i+len(w)]].astype('f')
  a.append(logsumexp(x@v.T,1));b.append(logsumexp(x@w.T,1))
 p=softmax(np.array(a,dtype=float).T,1);y=np.array(b,dtype=float).T
 shift=np.zeros(y.shape[1]);log=[]
 for it in range(32):
  q=softmax(y+shift,1)
  log.append(float(np.sum(p*np.log(p/q))/len(y)))
  shift+=np.log(p.mean(0)/q.mean(0))
 assert np.all(np.diff(log)<1e-10)
 fn=f'{num}_{mode}.shift'
 shift.astype('<f4').tofile(fn)
 print(fn,log[0],log[-1],float(np.max(abs(shift))),flush=True)
 json.dump(log,open(fn+'.json','w'))
def test(num,mode,ds):
 m=Model(num,mode);shift=np.fromfile(f'{num}_{mode}.shift','<f4').astype(float)
 ids=np.load(ds+'.npy');r=[]
 for batch in np.array_split(ids,3 if num>=160 else 1):
  r.append(mass(m,batch))
 y,truth,grp,top,hit=(np.concatenate(v) for v in zip(*r))
 for flag,v in [('original',shift*0),('bias',shift)]:
  loss=(logsumexp(y+v,1)-truth-v[grp]).reshape(len(ids),-1).mean(1)
  acc=hit[np.arange(len(y)),(top+v).argmax(1)].mean()
  n=m.bytes+int(flag=='bias')*shift.size*4
  res=dict(model=num,mode=mode+'_'+flag,params=m.total,bytes=n,bpw=8*n/m.total,ppl=float(np.exp(loss.mean())),loss=loss.tolist(),accuracy=float(acc),count=len(y))
  print(num,mode,ds,flag,res['ppl'],res['bpw'],flush=True)
  json.dump(res,open(f'{num}_{mode}_{flag}_{ds}.json','w'))
if __name__=='__main__':
 num=int(sys.argv[1])
 for mode in sys.argv[2:]:
  calibrate(num,mode);test(num,mode,'extra')

from all import Full,Chosen,np,json
from model import Model
from scipy.special import logsumexp
from pathlib import Path
import time,os
ids=np.load('hold.npy')
def grams(a):return {tuple(t[j:j+8]) for t in a for j in range(len(t)-7)}
seen=grams(np.vstack([np.load(x+'.npy') for x in ('cal','dev')]))
keep=[]
for w in ids:
 g=grams([w]);keep.append(not bool(g&seen));seen.update(g)
np.save('clean.npy',keep)
print('keep',sum(keep),flush=True)
d={}
for name,m in [('safe',Model(70,'safe')),('negative',Chosen('negative')),('joint',Full('joint')),('plain',Full('plain'))]:
 start=time.monotonic()
 # Cache weights for timing after decoding and compare full-vocabulary predictions.
 cached={k:list(m.stream(k)) for k in m.idx}
 m.stream=lambda k:iter(cached[k])
 hd=np.vstack([w for i,w in cached['embed_out.weight']])
 assert hd.shape==(50304,512)
 prep=time.monotonic()-start;start=time.monotonic()
 y=ids[:,1:].ravel().astype(int)
 raw=np.vstack([m.hidden(b) for b in np.array_split(ids,9)])
 dec=time.monotonic()-start
 loss=[];pred=[]
 for a in range(0,len(raw),256):
  z=raw[a:a+256]@hd.T
  labels=y[a:a+len(z)]
  lab=m.mapping[labels] if hasattr(m,'mapping') else labels
  loss.extend(logsumexp(z,axis=1)-z[np.arange(len(z)),lab])
  v=z.argmax(1);pred.extend(np.argsort(m.mapping)[v] if hasattr(m,'mapping') else v)
 sec=time.monotonic()-start
 loss=np.array(loss).reshape(-1,128).mean(1);pred=np.array(pred)
 d[name]=dict(bpw=m.bytes*8/m.total,bytes=m.bytes,load=prep,hidden=dec,seconds=sec,ppl=float(np.exp(loss.mean())),clean=float(np.exp(loss[keep].mean())),top1=float(np.mean(y==pred)))
 print(name,d[name],flush=True)
 np.savez('score_'+name+'.npz',loss=loss,pred=pred,target=y)
 if Path(name+'.json').exists():assert abs(json.load(open(name+'.json'))['ppl']/d[name]['ppl']-1)<1e-4
 json.dump(d,open('compare.json','w'),indent=2)
 del cached,hd

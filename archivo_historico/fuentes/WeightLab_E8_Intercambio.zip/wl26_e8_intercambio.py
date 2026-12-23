import os,sys,json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
root='/mnt/data/WL26'
os.chdir(root)
sys.path.insert(0,root)
from core26 import Fresh,Writer,z
base=Fresh('wl300')
models={k:Fresh('wl'+str(k)) for k in (250,300,350)}
keys=[f'gpt_neox.layers.{i}.attention.dense.weight' for i in range(6)]
datasets={k:np.load(k+'.npy') for k in ('cal','hold','long')}
datasets={'cal':datasets['cal'][:4,:33],'hold':datasets['hold'][:6,:65],'long':datasets['long'][:6,:65]}
wanted=np.unique(base.mapping[np.concatenate([a[:,:-1].ravel() for a in datasets.values()])])
realstream=base.stream
embeds=[]
for first,arr in realstream('gpt_neox.embed_in.weight'):
 for i in wanted[(wanted>=first)&(wanted<first+len(arr))]:
  embeds.append((i,arr[i-first:i-first+1].copy()))
weights={k:list(realstream(k)) for k in base.idx if 'embed' not in k}
def stream(k):
 if k=='gpt_neox.embed_in.weight':yield from embeds
 elif k in weights:yield from weights[k]
 else:yield from realstream(k)
base.stream=stream
var={(rate,k):models[rate].weight(k) for rate in models for k in keys}
def evaluate(data,changes):
 x=base.hidden(data,lambda k,w,_:var[changes[k],k] if k in changes else w)
 y=base.mapping[data[:,1:].ravel()]
 den=np.full(len(y),-np.inf); t=np.zeros(len(y)); best=den.copy();pred=np.zeros_like(y)
 for i,w in realstream('embed_out.weight'):
  r=x@w.T;den=np.logaddexp(den,logsumexp(r,1))
  s=(y>=i)&(y<i+len(w));t[s]=r[s,y[s]-i]
  top=r.max(1);pred=np.where(top>best,r.argmax(1)+i,pred);best=np.maximum(best,top)
 return den-t,pred==y
def delta(k,v):return models[v].idx[k][0][-1]-base.idx[k][0][-1]
singles={(k,v):evaluate(datasets['cal'],{k:v})[0].mean() for k in keys for v in (250,350)}
pairs=[(a,b) for a in keys for b in keys if a!=b and delta(a,350)+delta(b,250)<=-16]
print('factibles',len(pairs), flush=True)
if not pairs:raise ValueError('Sin pares bajo el presupuesto')
ind=min(pairs,key=lambda p:singles[p[0],350]+singles[p[1],250])
joint=min(pairs,key=lambda p:evaluate(datasets['cal'],{p[0]:350,p[1]:250})[0].mean())
print('seleccion',ind,joint,flush=True)
sizes={}
for name,p in [('ind',ind),('joint',joint)]:
 ch={p[0]:350,p[1]:250}
 old=base.idx['_order'] if '_order' in base.idx else None
 out=Writer(70,'/tmp/placeholder') if False else None
 path=Path(f'/tmp/wl26_e8_{name}.bin')
 # The fixed tensor index is external to this diagnostic. Count exact payload bytes with zero-filled slack.
 with path.open('wb') as f:
  for k,entries in base.idx.items():
   source=models[ch[k]] if k in ch else base
   for _,sh,offset,size in source.idx[k]:
    source.file.seek(offset)
    f.write(source.file.read(size))
  sizes[name]=[f.tell(),sum(delta(k,v) for k,v in ch.items())]
  limit=sum(e[-1] for vals in base.idx.values() for e in vals)
  assert f.tell()<=limit
  f.truncate(limit)
 print(name,'payload',sizes[name],'padded',path.stat().st_size,flush=True)
out={}
for name,ds in datasets.items():
 l0,c0=evaluate(ds,{})
 out[name]={}
 for label,p in [('base',None),('individual',ind),('conjunto',joint)]:
  l,c=(l0,c0) if p is None else evaluate(ds,{p[0]:350,p[1]:250})
  out[name][label]=dict(ppl=float(np.exp(l.mean())),acc=int(c.sum()),n=len(c),ganados=int((c&~c0).sum()),perdidos=int((~c&c0).sum()))
 print(name,out[name],flush=True)
Path('/tmp/wl26_e8_intercambio.json').write_text(json.dumps(dict(metrics=out,sizes=sizes,pairs=len(pairs),individual=ind,joint=joint),indent=2))

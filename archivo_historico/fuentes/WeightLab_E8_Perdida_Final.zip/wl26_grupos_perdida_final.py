import os,sys,json,struct
from pathlib import Path
from itertools import combinations
import numpy as np
from scipy.special import logsumexp
root='/mnt/data/WL26'
os.chdir(root)
sys.path.insert(0,root)
from core26 import Fresh,Model
import e8
base=Fresh('wl300')
fp=Model(70,'fp')
key='gpt_neox.layers.5.mlp.dense_4h_to_h.weight'
ds={k:np.load(k+'.npy')[:n,:t] for k,n,t in [('cal',6,49),('hold',8,65),('long',8,65)]}
w=fp.weight(key)
width=128
ng=w.shape[1]//width
blocks=[w[:,i*width:(i+1)*width].copy() for i in range(ng)]
def intercept(k,w,x):
 if k==key: signals.append(x.copy())
 return w
signals=[]
base.hidden(ds['cal'],intercept)
x=signals[0]
original_size=base.idx[key][0][-1]
# Include group offsets, plus pad each complete configuration to the original tensor size.
budgets=[(original_size-8*ng-16)//ng]*ng
step=width*w.shape[0]//16
blobs={}
outputs={}
for i,block in enumerate(blocks):
 xi=x[:,i*width:(i+1)*width]
 for d in (-1,0,1):
  blob,_=e8.matrix(block,e8.factor(xi,.05),budgets[i]+d*step)
  blobs[i,d]=blob
  outputs[i,d]=xi@e8.recover(blob,block.shape).T
target=x@w.T
err=sum(outputs[i,0] for i in range(ng))-target
plus=[outputs[i,1]-outputs[i,0] for i in range(ng)]
minus=[outputs[i,-1]-outputs[i,0] for i in range(ng)]
dot=lambda a,b:float(np.mean(a*b,dtype='float64'))
base_error=dot(err,err)
up=[2*dot(err,a)+dot(a,a) for a in plus]
down=[2*dot(err,a)+dot(a,a) for a in minus]
pairs=[(a,b) for a in combinations(range(ng),2) for b in combinations(range(ng),2) if not set(a)&set(b)]
add=np.array(up+down)
deltas=np.stack(plus+minus).reshape(2*ng,-1)
gram=(deltas@deltas.T)/deltas.shape[1]
def rank(pair,joint=False):
 a,b=pair
 indices=[*a,*(ng+i for i in b)]
 value=add[indices].sum()
 if joint:
  for i,j in combinations(indices,2):value+=2*gram[i,j]
 return value
one=min(pairs,key=rank)
joint=min(pairs,key=lambda p:rank(p,True))
print('pares',len(pairs),'individual',one,'conjunto',joint,flush=True)
def score(arr,mat):
 h=base.hidden(arr,lambda k,v,_:mat if k==key and mat is not None else v)
 y=base.mapping[arr[:,1:].ravel()]
 den=np.full(len(y),-np.inf); t=np.zeros(len(y)); top=den.copy();pred=np.zeros_like(y)
 for i,b in base.stream('embed_out.weight'):
  z=h@b.T
  den=np.logaddexp(den,logsumexp(z,axis=1))
  take=(y>=i)&(y<i+len(b)); t[take]=z[take,y[take]-i]
  mx=z.max(1); pred=np.where(mx>top,z.argmax(1)+i,pred);top=np.maximum(top,mx)
 return den-t,pred==y
def load_split(tag, p):
 entries=[blobs[i,1 if p and i in p[0] else -1 if p and i in p[1] else 0] for i in range(ng)]
 dest=Path('/tmp')/f'wl26_final_{tag}.bin'
 with dest.open('wb') as f:
  f.write(struct.pack('<II',ng,width))
  f.write(struct.pack('<'+'Q'*ng,*map(len,entries)))
  for b in entries:f.write(b)
  assert f.tell()<=original_size
  f.truncate(original_size)
 with dest.open('rb') as f:
  count,wid=struct.unpack('<II',f.read(8))
  sizes=struct.unpack('<'+'Q'*count,f.read(8*count))
  return np.concatenate([e8.recover(f.read(b),(w.shape[0],wid)) for b in sizes],axis=1)
orders=[sorted(pairs,key=rank)[:4],sorted(pairs,key=lambda p:rank(p,True))[:4]]
shortlist=list(dict.fromkeys([p for order in orders for p in order]))
trial=[]
for i,p in enumerate(shortlist):
 mat=load_split('trial',p)
 l,c=score(ds['cal'],mat)
 trial.append((float(l.mean()),p))
 print('candidato',i,p,float(np.exp(l.mean())),flush=True)
winner=min(trial)[1]
print('elegido por perdida final',winner,'candidatos',len(trial),flush=True)
matrices={tag:load_split(tag,p) for tag,p in [('uniforme',None),('individual',one),('conjunto',joint),('perdida_final',winner)]}
report={}
for part,arr in ds.items():
 bl,bc=score(arr,None)
 report[part]={}
 for tag,mat in [('archivo_e8',None),*matrices.items()]:
  l,c=(bl,bc) if tag=='archivo_e8' else score(arr,mat)
  report[part][tag]=dict(ppl=float(np.exp(l.mean())),aciertos=int(c.sum()),n=len(c),ganados=int((c&~bc).sum()),perdidos=int((~c&bc).sum()))
 print(part,report[part],flush=True)
Path('/tmp/wl26_grupos_perdida_final.json').write_text(json.dumps(dict(matriz=key,n_grupos=ng,ancho=width,presupuesto=original_size,par_individual=one,par_conjunto=joint,ganador_perdida_final=winner,candidatos=trial,resultados=report),indent=2))

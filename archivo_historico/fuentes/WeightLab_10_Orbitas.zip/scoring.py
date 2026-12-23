from vocab import *
from model import norm
import patch
M=6*T
P=8*T
def get(path):
 with np.load(out/path) as z:
  assert int(z['l'])==27
  return z['x']
def normalize(x):
 with np.load(out/'tiny.npz') as z:w=z['model.norm.weight'].astype('f')
 return norm(x,w,1e-6)
def metric(names,x,labels,blocks,patches=None,witness=None):
 # Streaming over the entire vocabulary, preserving cross-entropy, KL, top-1.
 labels=labels.ravel()
 n=len(labels)
 m=len(names)
 assert len(x)==m and x.shape[1]==n
 mx=np.full((m,n),-np.inf,'d')
 target=np.full_like(mx,np.nan)
 pred=np.full((m,n),-1,'i')
 den=np.zeros_like(mx);diff=np.zeros_like(mx)
 started=0
 plain=[j for j,k in enumerate(names) if k in ['nominal','body','old']]
 quant=[j for j,k in enumerate(names) if j not in plain and k not in ('patch','direct')]
 patches=patches or {}
 for i,WT,WQ in blocks:
  assert i==started
  for s in range(0,len(WT),2048):
   w=WT[s:s+2048];q=WQ[s:s+2048];start=i+s
   z=np.empty((m,n,len(w)),'f')
   if plain:z[plain]=(x[plain].reshape(-1,w.shape[1])@w.T).reshape(len(plain),n,-1)
   if quant:z[quant]=(x[quant].reshape(-1,w.shape[1])@q.T).reshape(len(quant),n,-1)
   for tag,coeff in patches.items():
    j=names.index(tag);b=names.index('acc')
    z[j]=z[b]+patch.apply(x[b],coeff,slice(start,start+len(w)))
   assert np.isfinite(z).all()
   sel=np.where((labels>=start)&(labels<start+len(w)))[0]
   target[:,sel]=z[:,sel,labels[sel]-start]
   if witness is not None:witness.add(z,sel,labels[sel]-start)
   arg=z.argmax(2);score=np.take_along_axis(z,arg[:,:,None],axis=-1)[:,:,0]
   pred=np.where(score>mx,start+arg,pred)
   newmx=np.maximum(mx,score)
   # difference of raw logits integrated under the reference softmax
   prob=np.exp(z[0]-newmx[0,:,None].astype('f'))
   diff*=np.exp(mx[0]-newmx[0])
   for j in range(1,m):diff[j]+=np.einsum('ij,ij->i',z[0]-z[j],prob,dtype='d')
   z-=newmx.astype('f')[:,:,None]
   np.exp(z,out=z)
   den*=np.exp(mx-newmx)
   den+=z.sum(2,dtype='d')
   mx=newmx
   del z
  started+=len(WT)
 assert np.isfinite(target).all()
 if witness is not None:assert started==V
 if witness is not None:witness.save(target,out/("witness_"+("main" if "nominal" in names else "extra")+".npz"))
 logz=mx+np.log(den)
 kl=diff/den[0]+logz-logz[0]
 assert kl.min()>-5e-5
 return dict(names=np.array(names),loss=logz-target,kl=kl,acc=pred==labels,conf=1/den,agree=pred==pred[0],pred=pred,labels=labels)
def print_report(r):
 for i,tag in enumerate(r['names']):
  print(tag, 'PPL %.6f acc %.6f KL %.6f'%(np.exp(r['loss'][i].mean()),r['acc'][i].mean(),r['kl'][i].mean()),flush=True)
def score(split):
 c=get('matched.npz')
 if split=='past':
  w=np.load('past12.npz');x=c[-96:]
  def it():
   for j in range(19):
    h=np.memmap(src/f'H{j}','<f2','r').reshape(-1,D).astype('f')
    yield j*8192,h,h
  r=metric(['old'],normalize(x[None]),w['ids'][:,1:],it())
  print('historical max diff',np.max(np.abs(w['nll'].ravel()-r['loss'][0])),'hits changed',np.sum(w['acc'].ravel()!=r['acc'][0]),flush=True)
 else:
  pp={k:patch.load(out/p) for k,p in [('patch','output.npz'),('direct','direct.npz')]}
  if split=='main':
   t,e,a,d=get('state.npz')[:,M:]
   ids=tokens()[6:,1:]
   names=['nominal','matched','none','acc','local','head','body','patch','direct']
   x=np.stack([t,c[:P],e,a,d,t,a,a,a])
  elif split=='extra':
   e,a,d,early,late=get('replay.npz')[:,:P]
   ids=np.load('extra.npy')[:8,1:]
   names=['matched','none','acc','local','early','late','patch','direct']
   x=np.stack([c[P:2*P],e,a,d,early,late,a,a])
  elif split=='check':
   e,a,d=get('replay.npz')[:3,P:]
   ids=tokens()[6:7,1:];names=['none','acc','local'];pp={}
   x=np.stack([e,a,d])
  else:raise ValueError(split)
  from certificate import Witness
  ww=Witness(names,len(ids)*128) if split in ("main","extra") else None
  r=metric(names,normalize(x),ids,patch.heads(),pp,ww)
 np.savez('score_'+split+'.npz',**r)
 print_report(r)
def test():
 from scipy.special import logsumexp
 gen=np.random.default_rng(16);x=gen.normal(size=(4,42,16)).astype('f')
 y=gen.integers(0,5068,size=42)
 W,Q=gen.normal(size=(2,5068,16)).astype('f')
 U,V=gen.normal(size=(16,2)).astype('f'),gen.normal(size=(2,5068)).astype('f')
 g=np.array([.5,.1],'f');x[-1]=x[1]
 r=metric(['nominal','acc','local','patch'],x,y,[(0,W[:2307],Q[:2307]),(2307,W[2307:],Q[2307:])],{'patch':[U,V,g]})
 z=np.stack([x[0]@W.T,x[1]@Q.T,x[2]@Q.T,x[1]@Q.T+((x[1]@U)*g)@V]).astype('d')
 l=z-logsumexp(z,axis=2,keepdims=True)
 np.testing.assert_allclose(r['loss'],-l[:,np.arange(len(y)),y],atol=2e-5)
 np.testing.assert_allclose(r['kl'],(np.exp(l[0])*(l[0]-l)).sum(2),atol=2e-5)
 np.testing.assert_array_equal(r['pred'],z.argmax(2))
 print('Dense and streaming metrics agree.')
if __name__=='__main__':
 for split in sys.argv[1:]:
  if split=='--test':test()
  else:score(split)

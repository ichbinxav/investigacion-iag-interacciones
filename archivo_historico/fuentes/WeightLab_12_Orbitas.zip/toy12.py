"""Small integration test of the allocator on artificial utility data. No model results."""
import tempfile,numpy as np,sys,json,os
from pathlib import Path
from source16 import info
from choose12 import CODES,solve
from bound12 import run as bounds
from law12 import study
from statistics12 import analyze
from contextlib import redirect_stdout
def test():
 path=Path('.').absolute()
 with tempfile.TemporaryDirectory() as work:
  os.chdir(work)
  for n in ('reference','test7.npy','extra.npy','GPTQ.npz'):
   Path(n).symlink_to(path/n)
  rng=np.random.default_rng(42)
  keys=[f'model.layers.{i}.'+q+'_proj' for i in range(28) for q in ['self_attn.q','self_attn.k','self_attn.v','self_attn.o','mlp.gate','mlp.up','mlp.down']]
  rows=[];body={}
  for k in keys:
   m,d=info[k+'.weight'][3];a=d//512
   sz=rng.integers(low=187000,high=200000,size=(a,2))*(m//512)
   sz[:,1]+=38000*(m//512);sz=(sz*.525).astype('i8')
   body[k]=dict(d=d,m=m,fixed=8+2*d+4*a,sizes=sz.tolist())
   for j in range(a):rows.append((k,int(k.split('.')[2]),j,m*512,*sz[j]))
  key,l,j,n,lo,hi=map(np.array,zip(*rows))
  m=len(rows)
  stats=rng.uniform(.25,1,(m,2,5));stats[:,1]*=.25;stats[:,:,0]=np.array([lo,hi]).T
  np.savez('features12.npz',key=key,n=n,stripe=j,layer=l,stats=stats,prior=rng.random(m)+.1,vector=rng.normal(size=(m,2,64)),fisher=stats[:,:,1:2]*rng.random((m,2,64)))
  fixed=sum(x['fixed'] for x in body.values())
  common=int(3331832224-.5*(lo+hi).sum()-fixed)
  assert common>0
  json.dump(dict(body=body,parameters=7615616512,max_bytes=3331832224,common={'a':[common,None]}),open('bytes12.json','w'))
  solve();study();bounds()
  y=np.concatenate([np.load(fn+'.npy')[:8,1:].ravel() for fn in ('test7','extra')])
  pred=rng.integers(40,size=(5,2048));loss=rng.uniform(1,6,(5,2048))
  np.savez('scores12.npz',names=CODES,labels=y,pred=pred,loss=loss,conf=np.full_like(loss,.42),acc=pred==y)
  a=analyze()
  assert a['main_best']==a['extra_best']=='GPTQ' and not any(m['both'] for m in a['models'].values())
  os.chdir(path)
if __name__=='__main__':
 with open(os.devnull,'w') as f,redirect_stdout(f):test()
 print('Allocator and statistics passed on artificial data, isolated directory.')

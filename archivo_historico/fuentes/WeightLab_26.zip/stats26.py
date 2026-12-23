from pathlib import Path
import numpy as np,json
def stats(ds):
 ref=np.load('wl400_'+ds+'.npz');Q=ref['pred']==ref['target'];out={}
 n=len(ref['loss']);rng=np.random.default_rng(26)
 for key in ['fp','safe','negative','orig26','balance','select','impact','wl250','wl275','wl300','wl325','wl335','wl340','wl345','wl350','wl400']:
  path=Path(key+'_'+ds+'.npz')
  if not path.exists():continue
  x=np.load(path);assert np.array_equal(x['target'],ref['target'])
  dev=x['loss'].astype(float)-ref['loss'];w=x['pred']==x['target']
  z=np.concatenate([dev[rng.integers(n,size=(500,n))].mean(1) for _ in range(20)])
  ci=np.expm1(np.quantile(z,[.025,.975]))
  size=Path('70_'+key+'.bin').stat().st_size if key!='fp' else 70426624*2
  out[key]=dict(bytes=size,bpw=size*8/70426624,ppl=float(np.exp(x['loss'].mean())),increase=float(np.expm1(dev.mean())),ci=ci.tolist(),acc=float(w.mean()),correct=int(w.sum()),gain=int(sum(w&~Q)),lost=int(sum(Q&~w)),saving=float(1-size/Path('70_wl400.bin').stat().st_size))
  print(ds,key,*[round(x,4) for x in [out[key]['bpw'],out[key]['ppl'],out[key]['increase'],*ci]],int(w.sum()),int(sum(w&~Q)),int(sum(Q&~w)))
 return out
if __name__=='__main__':json.dump({k:stats(k) for k in ('hold','external','fresh','long') if Path('wl400_'+k+'.npz').exists()},open('stats26.json','w'),indent=2)

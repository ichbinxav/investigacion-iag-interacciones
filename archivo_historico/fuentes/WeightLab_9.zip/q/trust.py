"""Conservative trust-region follow-up on Qwen 1.5B. Split and objective same as first pass; test not used for choices."""
import time,json,os
from qcore import Qwen,np
from globalfit import produce,evaluate_many,serial,scaled,readcs
def main():
 t=time.time();s=Qwen()
 a=np.load('cal7.npy');cal=a[:4,:65];dev=a[4:,:65]
 variants=produce(s,cal)
 opts=[('base',None,0.)]
 for name,(c,b,size) in variants.items():
  for alpha in [.02,.10]:opts.append((f'{name}@{alpha}',c,alpha))
 print('--- TRUST REGION DEVELOPMENT ---',len(opts),flush=True)
 dr=evaluate_many(s,dev,opts,3);best=min(dr,key=lambda k:dr[k]['ppl']);print('chosen',best,flush=True)
 if best=='base':c=None;size=0
 else:
  key,a=best.split('@');a=float(a);c,b,_=variants[key];c=scaled(c,a)
  size=serial(c,None if b is None else b.astype('f')*a,'q_trust.npz')
  assert s.size+size<=s.n*5//16
  c=readcs('q_trust.npz',s.L)
 test=np.load('test7.npy')[::3]
 parts=[evaluate_many(s,a,[('trust_selected',c,1.)],1)['trust_selected'] for a in np.array_split(test,2)]
 loss=sum([a['loss'] for a in parts],[]);acc=sum([a['acc'] for a in parts],[]);tr={'trust_selected':dict(ppl=float(np.exp(np.mean(loss))),loss=loss,acc=acc)}
 out=dict(params=s.n,basebytes=s.size,correctionbytes=size,selected=best,dev=dr,test=tr,seconds=time.time()-t)
 print('done',time.time()-t,flush=True);json.dump(out,open('q_trust_result.json','w'))
if __name__=='__main__':main()

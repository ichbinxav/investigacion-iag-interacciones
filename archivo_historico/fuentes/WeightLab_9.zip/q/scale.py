"""Small global line search around the selected Qwen trust step, same rank and bytes."""
import time,json,os,numpy as np
from qcore import Qwen
from globalfit import readcs,scaled,serial,evaluate_many
s=Qwen();r=json.load(open('q_trust_result.json'));c=readcs('q_trust.npz',s.L)
a=np.load('cal7.npy');dev=a[4:,:65]
opts=[('alpha0.5',c,.5),('alpha1.5',c,1.5),('alpha2',c,2.)]
d=evaluate_many(s,dev,opts,2);d['alpha1']={'ppl':r['dev'][r['selected']]['ppl']}
best=min(d,key=lambda k:d[k]['ppl']);print('scale chose',best,flush=True)
if best=='alpha1':
 out=dict(selected='alpha1',dev=d,test=r['test'],correctionbytes=r['correctionbytes'],basebytes=s.size,params=s.n)
else:
 c=scaled(c,float(best[5:]));size=serial(c,path='q_scale.npz');assert s.size+size<=s.n*5//16
 c=readcs('q_scale.npz',s.L);test=np.load('test7.npy')[::3]
 p=[evaluate_many(s,a,[('scale_selected',c,1.)],1)['scale_selected'] for a in np.array_split(test,2)]
 loss=sum([a['loss'] for a in p],[]);acc=sum([a['acc'] for a in p],[])
 out=dict(selected=best,dev=d,test={'scale_selected':dict(ppl=float(np.exp(np.mean(loss))),loss=loss,acc=acc)},correctionbytes=size,basebytes=s.size,params=s.n)
json.dump(out,open('q_scale_result.json','w'));print('done',out['test'],flush=True)

import time,json
from qcore import Qwen,np
from globalfit import produce,select,evaluate_many
from common import trim
def main():
 t=time.time();s=Qwen()
 a=np.load('cal7.npy');cal=a[:4,:65];dev=a[4:,:65]
 print('params',s.n,'bytes',s.size,'strict budget',s.n*5//16-s.size,flush=True)
 # reference logits not resident for 1.5B; train with real next-token NLL, exact adjoint, cal only
 variants=produce(s,cal)
 best,c,size,dr=select(s,variants,dev,'q_selected')
 # matching previously scored 128-token windows. Fixed every third, no selection from test losses.
 test=np.load('test7.npy')[::3];np.savez('q_split.npz',cal=cal,dev=dev,test=test)
 print('--- TEST ---',len(test)*128,flush=True)
 tr=evaluate_many(s,test,[('selected',c,1.)],1)
 for name,src in [('base','fit_score.json'),('ref','ref_score.json')]:
  r=json.load(open(src));v=np.array(r['samples'])[::3];tr[name]=dict(loss=v[:,0].tolist(),acc=v[:,1].tolist(),ppl=float(np.exp(v[:,0].mean())))
 out=dict(params=s.n,basebytes=s.size,refbytes=json.load(open('ref_size.json'))['bytes'],correctionbytes=size,selected=best,variant_sizes={k:v[2] for k,v in variants.items()},dev=dr,test=tr,seconds=time.time()-t)
 print('selected',best,'test',tr['selected']['ppl'],'base',tr['base']['ppl'],'ref',tr['ref']['ppl'],flush=True)
 json.dump(out,open('q_result.json','w'))
if __name__=='__main__':main()

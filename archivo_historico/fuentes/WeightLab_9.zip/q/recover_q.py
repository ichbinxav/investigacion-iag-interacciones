"""Initial Qwen selection was unchanged baseline; reuse exact same token test loss records from WL7."""
import json,re,os,numpy as np
tr={}
for name,src in [('base','fit_score.json'),('ref','ref_score.json')]:
 r=json.load(open(src));v=np.array(r['samples'])[::3];tr[name]=dict(loss=v[:,0].tolist(),acc=v[:,1].tolist(),ppl=float(np.exp(v[:,0].mean())))
tr['selected']=tr['base'].copy()
d={}
for line in open('q.log'):
 m=re.match(r'^(base|[A-Za-z_+]+@[0-9.]+) ([0-9.]+)$',line.strip())
 if m:d[m[1]]={'ppl':float(m[2])}
assert min(d,key=lambda k:d[k]['ppl'])=='base'
out=dict(params=1543714304,basebytes=os.path.getsize('fit.e8'),refbytes=json.load(open('ref_size.json'))['bytes'],correctionbytes=0,selected='base',dev=d,test=tr,note='Test evaluation was killed by memory after base was selected; exact matching historical base/reference results for the same tokens reused, no new forward claimed.')
json.dump(out,open('q_result.json','w'));print(out['test'])

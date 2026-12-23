import json,numpy as np
from pathlib import Path
def paired(a,b):
 x=np.asarray(a)-np.asarray(b)
 delta=np.expm1(x.mean())
 ci=[]
 for seed in [733207,9318,100]:
    rng=np.random.default_rng(seed)
    v=np.concatenate([x[rng.integers(0,len(x),(1000,len(x)))].mean(1) for i in range(20)])
    ci.append(np.expm1(np.quantile(v,[.025,.975])).tolist())
 # Adjacent groups of four as sensitivity analysis with unequal last group
 rng=np.random.default_rng(733207)
 z=[x[j:j+4] for j in range(0,len(x),4)]
 ix=rng.integers(0,len(z),(20000,len(z)))
 v=np.array([p.sum() for p in z])[ix].sum(1)/np.array([len(p) for p in z])[ix].sum(1)
 return dict(n=len(x),delta_loss=x.mean(),relative=float(delta),ci=ci[0],replicas=ci[1:],group4=np.expm1(np.quantile(v,[.025,.975])).tolist())
rows={}
for path in sorted(Path('.').glob('*_fresh7.json')):
 r=json.load(path.open());rows[path.stem[:-7]]=r
for path in sorted(Path('../big').glob('*_score.json')):
 r=json.load(path.open());r['loss']=np.array(r.pop('samples'))[:,0].tolist()
 rows['q_'+r['tag']]=r
out={}
for name,r in rows.items():
 key=name.split('_')[0];ref={'70':'70_safe_base','1000':'1000_ref_base','q':'q_ref'}[key]
 base={'70':'70_pkg25_base','1000':'1000_mix_base','q':'q_wl7'}[key]
 s=dict(ppl=r['ppl'],acc=r.get('accuracy',r.get('acc')),vs_ref=paired(r['loss'],rows[ref]['loss']),vs_base=paired(r['loss'],rows[base]['loss']))
 if 'ext' in r:
    s.update(ext_ppl=float(np.exp(np.mean(r['ext']))),ext_acc=r['ext_acc'],ext_vs_ref=paired(r['ext'],rows[ref]['ext']))
 out[name]=s
 print(name,*[round(x,4) for x in [s['ppl'],s['acc'],100*s['vs_ref']['relative'],*np.multiply(100,s['vs_ref']['ci']),100*s['vs_base']['relative'],*np.multiply(100,s['vs_base']['ci']),s.get('ext_ppl',0),s.get('ext_acc',0)]])
json.dump(out,open('comparativa7.json','w'),indent=2)

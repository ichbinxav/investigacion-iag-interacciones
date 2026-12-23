"""Recompute the selection directly from per-token predictions, controls and sizes."""
from pathlib import Path
import numpy as np, json, csv, hashlib, sys, math
from uncertainty import analyze
P=7615616512
labels=[f'{i/10:.1f}' for i in range(25,41)]
def sizes():
 t=json.load(open('index.json'))
 assert t['parameters']==P and len(t['projections'])==196
 assert len(t['common'])==71
 assert all(k in t['common'] for k in ('format.json','config.json','tokenizer.json','tokenizer_config.json','generation_config.json'))
 assert all('s%d.npz'%l in t['common'] for l in range(28))
 assert all(f'{key}{j}.e8' in t['common'] for key in ['E','H'] for j in range(19))
 c=sum(v[0] for v in t['common'].values())
 total=np.full(16,c,dtype=np.int64)
 for k,q in t['projections'].items():
  masks=np.array([[int(v) for v in z] for z in q['which']])
  assert np.all(np.diff(masks,axis=0)>=0)
  lengths=q['low']+masks@np.array(q['delta'])
  for tag,n in zip(q['which'],lengths,strict=True):
   size,h=q['variants'][tag];assert len(bytes.fromhex(h))==32 and n==size
  total+=lengths
 assert np.array_equal(total,t['total'])
 assert np.all(total*80<=np.arange(25,41)*P)
 assert np.all(np.diff(total)>0)
 return total
def get(split):
 x=np.load('sweep_'+split+'.npz')
 y=np.load('test7.npy' if split=='main' else 'extra.npy')[:8,1:].ravel()
 assert np.array_equal(x['labels'],y) and np.array_equal(x['pred']==y,x['acc'])
 assert np.isfinite(x['loss']).all() and (x['loss']>=0).all()
 controls={};accs={};preds={}
 files=[('GPTQ.npz','nominal','GPTQ'),('awq/score_main.npz','awq','AWQ'),('GPTQ.npz','matched','GPTQ-E8')] if split=='main' else [('awq/score_extra.npz','awq','AWQ'),('score_extra.npz','matched','GPTQ-E8')]
 for file,key,ref in files:
  a=np.load(file);i=[str(k).lower() for k in a['names']].index(key)
  assert np.array_equal(a['labels'].ravel(),y)
  if 'ids' in a.files:assert np.array_equal(a['ids'],np.load('test7.npy' if split=='main' else 'extra.npy')[:8])
  assert np.array_equal(a['pred'][i].ravel()==y,a['acc'][i].ravel())
  controls[ref]=a['loss'][i].astype('d').ravel()
  accs[ref]=float(a['acc'][i].mean());preds[ref]=a['pred'][i]
 return x,controls,accs,preds
def decision():
 size=sizes()
 x,refs,accs,preds=get('main')
 assert np.array_equal(x['candidates'],np.arange(16))
 ref=np.stack(list(refs.values()))
 nw=8
 a=analyze(x['loss'].reshape(16,nw,128).mean(-1),ref.reshape(-1,nw,128).mean(-1),size*8/P,model_names=labels,control_names=list(refs))
 teacher=np.load('bf16.npz')
 assert np.array_equal(x['labels'],teacher['labels']) and np.array_equal(teacher['acc'],teacher['pred']==teacher['labels'])
 a['bf16']=dict(ppl=float(np.exp(teacher['loss'].mean())),top1=float(teacher['acc'].mean()))
 for row in a['controls']:
  row['top1']=accs[row['name']]
  row['agree_bf16']=float(np.mean(preds[row['name']]==teacher['pred']))
 best=refs[a['best_global']['name']]
 for i,row in enumerate(a['candidates']):
  row['bytes']=int(size[i])
  row['saved_vs_4_pct']=float(100*(1-size[i]*2/P))
  row['top1']=float(x['acc'][i].mean())
  row['agree_bf16']=float(np.mean(x['pred'][i]==teacher['pred']))
  assert abs(row['vs_all']['pct']-100*np.expm1(np.mean(x['loss'][i]-best)))<1e-8
 front=a['pareto']
 ids=[i for i in range(16) if i==0 or x['loss'][i].mean()<x['loss'][:i].mean(1).min()]
 assert [z['index'] for z in front['point']]==ids
 def distance(z):
  t=np.ptp(z);return np.zeros_like(z) if t==0 else (z-z.min())/t
 losses=x['loss'].mean(1)
 d2=distance(size)**2+distance(losses)**2
 assert np.argmin(d2)==front['compromise']['index']
 assert np.argmin(losses)==front['lowest_nll']['index']
 valid=np.where(losses-best.mean()<np.log(1.02))[0]
 assert (valid[0] if len(valid) else None)==(a['minima']['2']['point'] or {}).get('index')
 # Changes in the three unconstrained choices when one entire window is dropped.
 diagnostics=[]
 for i in range(nw):
  mask=np.repeat(np.arange(nw)!=i,128)
  cand=x['loss'][:,mask].mean(1);ctl=ref[:,mask].mean(1).min()
  passing=np.where(cand-ctl<np.log(1.02))[0]
  z=distance(size)**2+distance(cand)**2
  diagnostics.append(dict(omit=i,compromise=labels[int(np.argmin(z))],lowest=labels[int(np.argmin(cand))],passing=labels[int(passing[0])] if len(passing) else None))
 a['loo']=diagnostics
 json.dump(a,open('outcomes.json','w'),allow_nan=False,indent=2)
 with open('grid.csv','w') as f:
  w=csv.writer(f);w.writerow(['budget','bpw','bytes','PPL','pct_vs_best','upper95_sim_pct','passes_2','passes_2_sim','top1_pct','agreement_bf16_pct','pareto','distance']+['pct_vs_'+k for k in refs])
  for i,q in enumerate(a['candidates']):
   g=q['vs_all'];w.writerow([q['name'],q['budget'],q['bytes'],q['ppl'],g['pct'],g['upper_pct'],g['pct']<2,g['upper_pct']<2,q['top1']*100,q['agree_bf16']*100,i in ids,math.sqrt(d2[i])]+[q['vs_controls'][k]['pct'] for k in refs])
 with open('windows.csv','w') as f:
  w=csv.writer(f);w.writerow(['condition','window','NLL','top1'])
  for k,v in [('BF16',teacher['loss']),*refs.items(),*zip(labels,x['loss'])]:
   pred=teacher['pred'] if k=='BF16' else preds[k] if k in preds else x['pred'][labels.index(k)]
   for j in range(nw):w.writerow([k,j,v.reshape(nw,-1)[j].mean(),(pred==x['labels']).reshape(nw,-1)[j].mean()])
 print(a['bf16'],a['controls'],a['minima']['2']['point'],a['minima']['2']['simultaneous'],front['lowest_nll'],front['compromise'],front['sensitivity'])
 return a
if __name__=='__main__':decision()

"""Audit the post-hoc experiments separately. No changes to the primary grid."""
from extra_plan import plans
from uncertainty import analyze
from analyze11 import get,P,sizes,labels
import numpy as np,json,hashlib
def summarize():
 for line in open('supplement.sha256'):
  h,f=line.split();assert hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==h
 ps=plans()
 assert ps==json.load(open('extra_plan.json'))
 ans={}
 for split in ['main','extra']:
  x,ctrl,ac,pr=get(split)
  if split=='extra':ctrl['GPTQ']=np.load('gptq/score_extra.npz')['loss'][0].ravel()
  controls=np.stack([ctrl[k] for k in ('GPTQ','AWQ','GPTQ-E8')])
  r=np.load('refine_'+split+'.npz')
  assert np.array_equal(r['labels'],x['labels']) and r['options'].tolist()==[e['name'] for e in ps]
  discrepancy=float(np.max(abs(x['loss'][-1]-r['loss'][-1])))
  assert discrepancy<.002
  i=x['candidates'];costs=np.hstack([sizes()[i],[e['bytes'] for e in ps[:-1]]])
  all_ell=np.vstack([x['loss'],r['loss'][:-1]])
  titles=[labels[q] for q in i]+[e['name'] for e in ps[:-1]]
  a=analyze(all_ell.reshape(len(all_ell),8,128).mean(-1),controls.reshape(3,8,128).mean(-1),costs*8/P,model_names=titles,control_names=['GPTQ','AWQ','GPTQ-E8'])
  rows=[]
  for c,e in zip(a['candidates'][len(i):],ps[:-1],strict=True):
   j=c['index'];nll=all_ell[j].mean()
   assert abs(100*np.expm1(nll-controls.mean(1).min())-c['vs_all']['pct'])<1e-8
   base=x['loss'][list(i).index(14)]
   paired=all_ell[j]-base
   paired_windows=paired.reshape(8,128).mean(1)
   rows.append(dict(savings_vs_original39_bytes=int(sizes()[14])-e['bytes'],pct_vs_original39=float(100*np.expm1(paired.mean())),wins_vs_original39=int(np.sum(paired_windows<0)),name=c['name'],bytes=e['bytes'],bpw=e['bpw'],ppl=c['ppl'],pct=c['vs_all']['pct'],upper=c['vs_all']['upper_pct']))
  ans[split]=dict(duplicate_max=discrepancy,upper_comparisons=len(titles)*3,models=rows)
  print(split,ans[split])
 json.dump(ans,open('refine.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':summarize()

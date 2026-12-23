from pathlib import Path
import numpy as np, json
from analyze11 import sizes,P
def check():
 t=json.load(open('index.json'));b=sizes()
 d=json.load(open('shared.json'));p=json.load(open('replayed.json'))
 prefix=[]
 for l in range(28):
  seen=set()
  for i in range(16):
   signature=tuple(v['which'][i] for k,v in sorted(t['projections'].items()) if int(k.split('.')[2])<=l)
   seen.add(signature)
  prefix.append(len(seen))
 assert d['prefix_counts']==prefix and sum(prefix)==d['body_equivalents']
 assert p['n']==128 and p['max_diff']<.002 and p['total']==b[p['index']]
 g=np.load('gptq/score_main.npz');old=np.load('GPTQ.npz')
 k=old['names'].tolist().index('nominal')
 for key in ['loss','acc','pred','conf']:assert np.array_equal(old[key][k],g[key][0])
 a=json.load(open('outcomes.json'));c=json.load(open('confirmation.json'))
 for sp,src,rows in [('main',a['candidates'],np.arange(16)),('extra',c['candidates'],np.load('sweep_extra.npz')['candidates'])]:
  x=np.load(f'sweep_{sp}.npz');w=np.load(f'awq/score_{sp}.npz');r=np.load(f'gptq/score_{sp}.npz')
  assert np.array_equal(w['labels'],r['labels']) and np.array_equal(x['labels'],r['labels'])
  z=np.load('GPTQ.npz' if sp=='main' else 'score_extra.npz')
  ref=min(float(f['loss'].mean()) for f in (w,r))
  ref=min(ref,float(z['loss'][z['names'].tolist().index('matched')].mean()))
  assert len(src)==len(rows)
  for j,i in enumerate(rows):
   row=src[j];assert row['index']==i
   nll=np.mean(x['loss'][j],dtype='d')
   assert abs(row['ppl']-np.exp(nll))<1e-8
   assert abs(row['vs_all']['pct']-100*np.expm1(nll-ref))<1e-8
   assert np.array_equal(x['pred'][j]==x['labels'],x['acc'][j])
   assert abs(row['top1']-np.mean(x['acc'][j]))<1e-10
  print(sp,'direct checks',len(rows))
 q=json.load(open('resampling.json'))
 for key in ('min_rate','min_ppl','balance'):assert sum(q[key])==8**8
 assert q['classes']==6435
 print('Control replication, discrete paths, user choices and probabilities verified',sum(prefix),p)
if __name__=='__main__':check()

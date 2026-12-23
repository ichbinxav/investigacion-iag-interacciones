"""Cross-check measured rates, reductions and dual certificates from the archive."""
import numpy as np,json,hashlib,sys
from pathlib import Path
import package
def check(witness=Path('.')):
 r=json.load(open('results.json'));m=json.load(open('manifest.json'))
 n=m['params'];a=m['files'];sizes=m['totals']
 assert len(a)==298 and n==7615616512
 def size(names):return sum(a[k][0] for k in names)
 base=[k for k in a if not k.startswith(('c2_','c3_')) and k not in ['output.npz','direct.npz']]
 assert len(base)==240 and size(base)==sizes['none']
 for tag,prefix in [('acc','c2_'),('local','c3_')]:
  c=[k for k in a if k.startswith(prefix)]
  assert len(c)==28 and size(base+c)==sizes[tag]
 for tag,k in [('patch','output.npz'),('direct','direct.npz')]:
  assert sizes[tag]==sizes['acc']+a[k][0]
 assert sizes['patch']==sizes['direct']
 assert size(a)==sizes['all_variants']
 assert 2*8*max(sizes[k] for k in ['none','local','acc','patch','direct'])<=5*n
 matched=json.load(open('matched_sizes.json'))
 assert len(matched)==196
 assert sum(i[0] for i in matched.values())==6525288448*33//64+196*8
 assert sum(i[0] for i in matched.values())+size([k for k in base if not k.startswith('model.')])==sizes['matched']
 assert sizes['matched']*8<=4*n
 assert 5575381144==sizes['official_checkpoint']
 print('Measured sizes OK. Deployment bits', {k:round(v*8/n,6) for k,v in sizes.items()})
 gains=json.load(open('gains.json'))
 from patch import choose
 for name,k in [('separate','quadratics'),('direct','direct_quadratics')]:
  v=choose(np.array(gains[k]));assert v['gains']==gains[name]['gains'] and max(v['per_fold'])<=0.
 betares=json.load(open('beta.json'))
 zt=np.load('beta_scores.npz')
 assert Path('beta.f32').stat().st_size==4 and float(np.fromfile('beta.f32','<f4')[0])==betares['beta']
 assert 16*(sizes['patch']+4)<=5*n
 for offset,label in enumerate(['main','extra']):
  rows=slice(offset*1024,(offset+1)*1024)
  sc=np.load('score_'+label+'.npz')
  ix=sc['names'].tolist().index('patch')
  assert np.array_equal(zt['labels'][rows],sc['labels'])
  assert np.array_equal(zt['pred'][rows],sc['pred'][ix])
  assert np.max(np.abs(zt['nll'][0,rows]-sc['loss'][ix]))<2e-4
  assert abs(np.exp(zt['nll'][1,rows].mean())-betares[label]['ppl'])<1e-8
  ref=sc['loss'][sc['names'].tolist().index('matched')]
  assert abs(100*np.expm1((zt['nll'][1,rows]-ref).mean())-betares[label]['matched'][0])<1e-6
 print('Temperature, rates and paired labels OK.')
 q=json.load(open('certificate.json'))
 for split in ['main','extra']:
  t=q[split];results=r[split]['models']
  z=np.load(witness/f'witness_{split}.npz')
  s=np.load(f'score_{split}.npz')
  assert np.array_equal(s['labels'],z['label']) and int(z['total'])==152064 and len(s['labels'])==1024
  assert t['retained']==2401
  for k in t['names']:assert np.log(results[k]['ppl'])>=t['lower_NLL']-1e-6
  for k,u in t['upper_NLL'].items():
   assert np.log(results[k]['ppl'])<=u+1e-6
   assert np.isclose(t['margin_nats'][k],t['lower_NLL']-u)
   assert t['excluded'][k]==(t['margin_nats'][k]>.02)
  print(split,'bounds consistent with full scores',t['excluded'])
 for f in Path('.').glob('*.sha256'):
  for line in f.read_text().splitlines():
   sha,name=line.split()
   assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
 print('Protocols, gains, identity checks OK.')
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else Path('.'))

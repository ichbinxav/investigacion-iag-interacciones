from pathlib import Path
import numpy as np,json
stats=json.load(open('stats26.json'))
for ds,models in stats.items():
 ref=np.load('wl400_'+ds+'.npz')
 for k,x in models.items():
  t=np.load(k+'_'+ds+'.npz')
  assert np.array_equal(t['target'],ref['target'])
  p=np.exp(t['loss'].astype(float).mean())
  assert abs(p/x['ppl']-1)<.00001
  assert abs((p/models['wl400']['ppl']-1)-x['increase'])<.00002
  a=t['target']==t['pred'];b=ref['target']==ref['pred']
  assert a.sum()==x['correct'] and (a&~b).sum()==x['gain'] and (b&~a).sum()==x['lost']
  path=Path(f'70_{k}.bin')
  if path.exists():assert path.stat().st_size==x['bytes']
 print(ds,len(models),len(ref['target']))
e,f,l=[set(np.load(i+'_indices.npy')) for i in ['ext','fresh','long']]
assert not e&f and not f&l and not l&e
c=json.load(open('qwen/language.json'));m=json.load(open('qwen/mix_language.json'))
a=Path('qwen/mix_manifest.json').read_bytes()
assert (len(a)+sum(t[0] for t in json.loads(a).values()))*8/7615616512==m['bpw']
assert set(json.loads(a))==set(json.load(open('qwen/validation.json')))
for k,v in {**c,'archive':m}.items():
 assert v['truth'][:144]==m['truth'][:144]
 loss=np.array(v['loss'][:144]);assert np.isfinite(loss).all()
 print(k,np.exp(loss.mean()),sum(np.array(v['pred'][:144])==m['truth'][:144]))
print('OK')

import os,json,numpy as np
rng=np.random.default_rng(20261220)
def calc(name,a,b,rate):
 v=np.array(a['loss']);r=np.array(b['loss']);d=v-r
 ix=rng.integers(0,len(d),(20000,len(d)));ci=np.percentile(100*np.expm1(d[ix].mean(1)),[2.5,97.5])
 print(name,f'{rate:.9f} bits',f'PPL {np.exp(v.mean()):.6f}',f'gap {100*np.expm1(d.mean()):.4f}%',f'CI {ci.round(4)}',f'accuracy {np.mean(a["acc"]):.6f}',f'windows {len(v)}')
r=json.load(open('1b_result.json'));t=r['test'];n=r['params'];print('Pythia 1B',n)
for key,b in [('ref',r['refbytes']),('base',r['basebytes']),('selected',r['basebytes']+r['correctionbytes']),('control',r['controlbytes'])]:calc(key,t[key],t['ref'],8*b/n)
calc('selected vs base',t['selected'],t['base'],8*(r['basebytes']+r['correctionbytes'])/n);calc('selected vs matched control',t['selected'],t['control'],8*(r['basebytes']+r['correctionbytes'])/n)
if os.path.exists('fisher_result.json'):
 f=json.load(open('fisher_result.json'));print('Fisher selected',f['selected'],'full linear/quadratic',f['full_surrogate'],'diag',f['diag_surrogate'])
 if 'test' in f and f['test']:
  calc('Fisher test',f['test']['fisher_selected'],t['ref'],8*(f['basebytes']+f['correctionbytes'])/n)
q=json.load(open('q/q_result.json'));t=q['test'];n=q['params'];print('Qwen 1.5B',n)
calc('ref',t['ref'],t['ref'],8*q['refbytes']/n);calc('base',t['base'],t['ref'],8*q['basebytes']/n)
r=json.load(open('q/q_trust_result.json'));y=r['test']['trust_selected'];rate=8*(r['basebytes']+r['correctionbytes'])/n
calc('trust selected',y,t['ref'],rate);calc('trust vs base',y,t['base'],rate)

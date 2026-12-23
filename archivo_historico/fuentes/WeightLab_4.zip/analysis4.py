import numpy as np,json
from pathlib import Path
def read(n):return json.loads(Path(n+'.json').read_text())
def py(tag):
 a=read('prev/70_'+tag+'_test')
 b=read('prev/70_'+tag+('_original' if tag in ('opt','g4') else '')+'_extra')
 assert a['bytes']==b['bytes']
 return a,np.array(a['loss']+b['loss'])
def compare(x,y):
 d=x-y
 rng=np.random.default_rng(20261220)
 ci=np.quantile(np.exp(rng.choice(d,(20000,len(d))).mean(1))-1,[.025,.975])
 return dict(ppl=float(np.exp(x.mean())),ref=float(np.exp(y.mean())),change_pct=float(np.expm1(d.mean())*100),ci_pct=(ci*100).tolist(),n_windows=len(d))
a,x=py('v4c')
out={}
for tag in ('opt','g4','ref','safe'):
 b,y=py(tag)
 out['Pythia_vs_'+tag]=compare(x,y)
assert a['bytes']*8<=2.5*a['params']
if Path('q/wl4_test.json').exists():
 r=read('q/wl4_counts');assert r['bpw']<=2.5
 out['Qwen_vs_fb']=compare(*[np.array(read('q/'+tag+'_test')['samples'])[:,0] for tag in ['wl4','fb']])
if __name__=='__main__': print(json.dumps(out,indent=2))
Path('metrics.json').write_text(json.dumps(out,indent=2))

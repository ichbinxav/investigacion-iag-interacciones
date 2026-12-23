import json,numpy as np
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
T=json.load(open(A+'textos.json'));L=lambda n:np.load(A+f'wiki/sellado/{n}.npy')
ix=[np.array([i for i,t in enumerate(T) if t['parte']=='examen' and t['idioma']==l]) for l in('en','es','zh')]
d=L('comps3')-L('awq_of')
def up(s):
  g=np.random.default_rng(s);v=np.mean([d[x[g.integers(0,60,(20000,60))]].mean(1) for x in ix],0);return 100*np.expm1(np.percentile(v,97.5))
print('seed7 upper',up(7));u=np.array([up(s) for s in range(100)]);print('seeds 0-99, project resampling scheme: upper<0 (cumple) in',(u<0).sum(),'range',u.min(),u.max())
import glob
for w in('orig','gptq_of','awq_of'):
  S=L(w);seen={}
  for f in glob.glob(A and f'/private/tmp/claude-501/s/042050857586/scratchpad/verifica_nuevos/loss_{w}_*.npy'):
    a,n=map(int,f[:-4].split('_')[-2:]);x=np.load(f)
    if a==7:continue
    for i in range(n):seen[a+i]=x[i]-S[a+i]
  print(w,'texts',len(seen),'max',max(map(abs,seen.values())))

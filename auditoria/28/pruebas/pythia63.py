# Las 8 ventanas de pythia_replay.json frente a las 63 guardadas en el mismo ZIP. Solo lectura de perdidas archivadas.
import json,numpy as np
from pathlib import Path
A=Path(__file__).parent;P=A/'py70' if (A/'py70').exists() else A
J=json.load(open('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/WeightLab_22_UNIFIED/pythia_replay.json'))
w=lambda a:a[:8064].reshape(63,128).mean(1)
safe=w(np.load(P/'safe_hold.npy')[:,0]);neg=w(np.load(P/'negative_hold.npy')[:,0]);H=np.load(P/'holdmetrics.npy');cho=w(H[0,0])
for n,a in(('safe',safe),('negative',neg),('chosen',cho)):print(n,'diferencia maxima con el JSON en las 8 primeras:',np.abs(a[:8]-J[n]['loss']).max())
r=np.random.default_rng(1);pc=lambda x:100*np.expm1(x)
for n,a in(('negative (la informada)',neg),('chosen',cho)):
 d=a-safe
 for k in(8,63):
  i=r.integers(k,size=(50000,k));print(f'{n} {k} ventanas: +{pc(d[:k].mean()):.3f} %  IC95 {np.round(pc(np.quantile(d[:k][i].mean(1),[.025,.975])),2)}')
 b=np.array([pc(d[s:s+8].mean()) for s in range(56)]);print('  tramos de 8 seguidas: min/mediana/max',np.round([b.min(),np.median(b),b.max()],2),'| con degradacion <= la publicada:',int((b<=pc(d[:8].mean())+1e-9).sum()),'de',len(b))

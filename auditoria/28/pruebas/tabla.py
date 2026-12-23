import json,numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent;r=np.random.default_rng(3);filas=[]
for s,c in((0,'k1'),(1,'k1b')):
 for b,m,off in(('2.5',7,3),('2.75',7,3),('3',7,3),('3.5',7,3),('3',15,None)):
  g=lambda v,m:{k:np.array(x) for k,x in json.load(open(T/f'r/{c}/{v}-b{b}-m{m}/kl.json')).items()}
  o,f=g('orig',m),g('fix',m);d0=g('orig',off)['kl'].mean() if off else float('nan');i=r.integers(64,size=(20000,64))
  q=np.quantile(f['kl'][i].mean(1)/o['kl'][i].mean(1)-1,[.025,.975])*100;dn=f['nll']-o['nll'];qn=np.quantile(dn[i].mean(1),[.025,.975])
  filas.append(dict(semilla=s,bits=b,mascara=m,kl_sin=round(d0,5),kl_antes=round(o['kl'].mean(),5),kl_despues=round(f['kl'].mean(),5),cambio_kl=round(100*(f['kl'].mean()/o['kl'].mean()-1),1),ic_kl=np.round(q,1).tolist(),dnll=round(dn.mean(),4),ic_nll=np.round(qn,4).tolist()))
  print(*filas[-1].values())
json.dump(filas,open(T/'reparto.json','w'),indent=1)

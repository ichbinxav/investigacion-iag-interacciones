import numpy as np,json
j=np.random.default_rng(2025).integers(63,size=(10000,63))
for k in ('bias25','negative_bridge','joint_bridge'):
 d=json.load(open(k+'.json'));a,b=np.array(d['loss' if k=='bias25' else 'window_loss'])
 x=b-a
 print(k,'PPL change %',np.expm1(x.mean())*100,'95%',np.quantile(np.expm1(x[j].mean(1))*100,[.025,.975]),'wins',sum(x<0),'vs safe %',np.expm1(np.mean(b-np.load('score_safe.npz')['loss']))*100)

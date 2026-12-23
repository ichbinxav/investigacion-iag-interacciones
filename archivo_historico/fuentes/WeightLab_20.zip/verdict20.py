from report20 import *
fair=np.load('fair20.npz');assert np.array_equal(fair['seq'],seq) and np.array_equal(fair['factor'],F)
B=fair['loss']; ib=B[:,:,:48].mean(2).argmin(1)
print('fair control bits',(3927362560+28*(3*3584+18944)+3584+38016)*8/n)
print('4b teacher KL before/after',fair['before'],fair['after'])
for adj in (False,True):
 v=cal if adj else L[:,4]
 t=B[np.arange(2),ib] if adj else B[:,4]
 print('adjusted',adj,'factor',F[ib] if adj else 1)
 print('4b full/kl historic clean',np.exp(np.stack([av(u) for u in t])))
 m=np.array([av(u) for u in [v[0],v[7],v[9],t[0],t[1]]]);r=m.min(0);r[0]=min(r[0],gptq)
 print('best',np.exp(r),'limits',1.02*np.exp(r),'choice PPL',np.exp(av(v[win])),'pct',100*np.expm1(av(v[win])-r))
 for u in t:
  d=row(v[win])-row(u)
  print('paired % CI',100*np.expm1(d.mean()),100*np.expm1(np.quantile(d[idx].mean(1),[.025,.975])))
 for j in range(1,7):print(tags[j],'pct best',100*np.expm1(av(v[j])-r))

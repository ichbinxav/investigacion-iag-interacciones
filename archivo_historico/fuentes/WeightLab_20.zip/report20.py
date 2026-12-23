import numpy as np
from rates16 import n
a=np.load('scores20.npz');seq=a['seq'];L=a['loss'];F=a['factor']
old=np.load('scores19.npz');aw=np.load('awloss.npz');ref=np.load('reference15.npz')
assert np.array_equal(seq,aw['seq']) and np.array_equal(seq,old['seq']) and np.array_equal(seq[11:17],ref['ids'][-6:])
assert np.array_equal(aw['factor'],F) and np.array_equal(old['factor'],F)
tags=['TC4v2','TC3.5','diag','short','full','gains','KL','TC4v1','WL19','AWQ','BF16']
L=np.concatenate([L,old['loss'][[1,4]],aw['loss'][None],old['loss'][[0]]])
ix=L[:,:,:48].mean(2).argmin(1)
cal=L[np.arange(len(tags)),ix];win=1+cal[1:7,:48].mean(1).argmin()
def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
seen=set().union(*(grams(r) for r in seq[:17]))
ok=[]
for i,row in enumerate(seq[17:]):
 if not seen.intersection(grams(row)):
  ok.append(i);seen.update(grams(row))
def row(v):return v[192:].reshape(24,24)[ok].mean(1)
def av(v):return np.array([v[48:192].mean(),row(v).mean()])
def size(j):
 if j==0:return 3927362560
 # grouped signed log2 scales in int8, output scale repeated by input group per matrix family
 return 3329046016+(28*(3*3584+18944) if j>=2 else 0)+(3584 if j>=3 else 0)+(56 if j==5 else 0)+(152064//4 if j==6 else 0)
gptq=ref['loss'][0].mean()
print('choice',win,tags[win],'GPTQ',np.exp(gptq),'clean rows',ok)
for j,k in enumerate(tags):
 if 0<j<7:assert size(j)*8<=3.5*n
 print(k,round(size(j)*8/n,6) if j<7 else '-',F[ix[j]],'dev',round(np.exp(cal[j,:48].mean()),3),'raw hist/new',np.round(np.exp(av(L[j,4])),3),'tuned hist/new',np.round(np.exp(av(cal[j])),3))
idx=np.random.default_rng(20).integers(len(ok),size=(10000,len(ok)))
for adj in (False,True):
 v=cal if adj else L[:,4]
 m=np.array([av(v[i]) for i in [0,7,9]]);r=m.min(0);r[0]=min(r[0],gptq)
 print('adjusted',adj,'reference',np.exp(r),'limits',1.02*np.exp(r),'choice PPL',np.exp(av(v[win])),'pct',100*np.expm1(av(v[win])-r))
 for j in [0,7,8,9]:
  d=row(v[win])-row(v[j])
  print('vs',tags[j],'% CI',100*np.expm1(d.mean()),100*np.expm1(np.quantile(d[idx].mean(1),[.025,.975])))
print('KL',a['before'],a['after'],a['bound'],np.bincount(a['choice']))
print('gain vector',np.load('gains20.npy'))

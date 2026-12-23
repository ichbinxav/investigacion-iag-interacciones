import numpy as np,os
from rates16 import rate,n
a=np.load('rescued.npz');L=a['loss'];seq=a['seq'];F=a['factor']
ref=np.load('reference15.npz')
assert np.array_equal(seq[11:17],ref['ids'][-6:])
gptq=np.exp(ref['loss'][0].mean())
print('GPTQ',gptq,'limit',1.02*gptq)
tags=['BF16','Q4','base','cancel','joint','salient','rotation','shared']
ix=L[:,:,:48].mean(2).argmin(1)
cal=L[np.arange(8),ix]
win=3+cal[3:,:48].mean(1).argmin()
print('dev choice',tags[win])
for j,k in enumerate(tags):
 s=rate(['bf16','q4','protected'][min(j,2)])[0]
 if j>=3:
  for i in range(28):
   with np.load(f'aux{i}.npz') as z:
    s+=sum(z[t].nbytes for t in z.files if t=='g'+str(j) or t.endswith('joint') and j in [4,5] or t.endswith('sal') and j>=5 or t.endswith('rot') and j>=6 or t=='decoder' and j==7)
  if j==7:s+=os.stat('basis18.npy').st_size
  s+=os.stat('fix%d.npz'%j).st_size
  assert s*8/n<=2.5
 if j==2:s+=os.stat('fix2.npz').st_size
 print(k,round(s*8/n,6),'raw old/new',*[round(np.exp(v.mean()),3) for v in [L[j,5,48:192],L[j,5,192:]]],'scale',F[ix[j]],'adjusted dev/old/new',*[round(np.exp(v.mean()),3) for v in [cal[j,:48],cal[j,48:192],cal[j,192:]]])
for sl in [slice(48,192),slice(192,None)]:
 print('oracle',np.exp(L[2:,:,sl].min((0,1)).mean()))
print('new total',len(seq[17:])*24)
def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
seen=set().union(*(grams(r) for r in seq[:17]))
ok=[]
for i,row in enumerate(seq[17:]):
 if not seen.intersection(grams(row)):
  ok.append(i);seen.update(grams(row))
print('clean rows',ok,len(ok)*24)
clean=cal[:,192:].reshape(8,24,24)[:,ok].mean(2)
print('clean adjusted',np.exp(clean.mean(1)))
print('clean raw',np.exp(L[:,5,192:].reshape(8,24,24)[:,ok].mean((1,2))))
idx=np.random.default_rng(18).integers(len(ok),size=(10000,len(ok)))
delta=clean[win]-clean[1]
print('clean adjusted relative %, bootstrap windows',100*np.expm1(delta.mean()),100*np.expm1(np.quantile(delta[idx].mean(1),[.025,.975])))
print('oracle clean',np.exp(L[2:,:,192:].min((0,1)).reshape(24,24)[ok].mean()))

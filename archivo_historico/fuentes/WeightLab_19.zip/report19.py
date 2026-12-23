from rates16 import *
import numpy as np
a=np.load('scores19.npz');L=a['loss'];seq=a['seq'];F=a['factor']
ref=np.load('reference15.npz')
assert np.array_equal(seq[11:17],ref['ids'][-6:])
gptq=np.exp(ref['loss'][0].mean())
print('GPTQ',gptq,'limit',1.02*gptq)
tags=['BF16','TC4','fixed','adaptive','paths','distill','shared','cancel']
ix=L[:,:,:48].mean(2).argmin(1)
cal=L[np.arange(8),ix]
win=3+cal[3:,:48].mean(1).argmin()
print('choice',win,tags[win])
def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
seen=set().union(*(grams(r) for r in seq[:17]))
ok=[]
for i,row in enumerate(seq[17:]):
 if not seen.intersection(grams(row)):
  ok.append(i);seen.update(grams(row))
print('clean rows',ok,len(ok)*24)
clean=cal[:,192:].reshape(8,24,24)[:,ok].mean(2)
raw=L[:,4,192:].reshape(8,24,24)[:,ok].mean(2)
def size(j):
 total=65536
 for k,(i,a,b,s) in info.items():
  m=(b-a)//2
  if len(s)==1 or j==0:total+=2*m;continue
  high=j==1 or 'layers' not in k or int(k.split('.')[2])<4 or 'attn' in k
  h=m if high else m//16 if 'down_proj' in k else 0
  if j==6 and 'lm_head' in k:h-=(152064-139264)*3584
  total+=(3*m+h)//8+m//64
 if j>=3:total+=24*3584//16*2
 if j==5:total+=3584*2
 if j==6:total+=29*3584*32*2
 if j==7:total+=28*3584*2
 return total
for j,k in enumerate(tags):
 s=size(j)
 if j>=2:assert s*8<=3.5*n
 print(k,s,round(s*8/n,6),'raw old/clean',round(np.exp(L[j,4,48:192].mean()),3),round(np.exp(raw[j].mean()),3),'factor',F[ix[j]],'adj dev/old/clean',*[round(np.exp(v.mean()),3) for v in [cal[j,:48],cal[j,48:192],clean[j]]])
idx=np.random.default_rng(19).integers(len(ok),size=(10000,len(ok)))
delta=clean[win]-clean[1]
print('clean adjusted relative %, bootstrap windows',100*np.expm1(delta.mean()),100*np.expm1(np.quantile(delta[idx].mean(1),[.025,.975])))
print('oracle old/clean',np.exp(L[2:,:,48:192].min((0,1)).mean()),np.exp(L[2:,:,192:].min((0,1)).reshape(24,24)[ok].mean()))

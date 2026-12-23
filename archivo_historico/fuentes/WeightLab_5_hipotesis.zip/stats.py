import numpy as np
from collections import defaultdict
d=defaultdict(list);b={};acc=defaultdict(int)
for line in open('meas.txt'):
 t,i,k,size,*rest=line.split();group='dev' if t=='dev' else 'eval'
 d[group,k]+=list(map(float,rest[:-1]));b[k]=8*int(size)/70426624;acc[group,k]+=int(rest[-1])
keys=list(b)
def ppl(x):return np.exp(np.mean(x))
pick=min(keys[1:],key=lambda k:ppl(d['dev',k]))
print('development selection',pick)
for t in ['dev','eval']:
 ref=np.array(d[t,'safe']);print(t,len(ref))
 idx=np.random.default_rng(42).integers(len(ref),size=(20000,len(ref)))
 for k in keys:
  z=np.array(d[t,k]);delta=z-ref
  print(k,round(b[k],6),round(ppl(z),3),round(100*np.expm1(delta.mean()),3),np.round(np.percentile(100*np.expm1(delta[idx].mean(1)),[2.5,97.5]),3),round(acc[t,k]/len(z)/1.28,3))

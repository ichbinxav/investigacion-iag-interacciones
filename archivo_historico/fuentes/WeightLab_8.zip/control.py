from repair import *
from pathlib import Path
num=1000;s=Model(num,'ref');m=Model(num,'mix')
z=np.load('1000_mix_states128.npz');ids=z['ids'];start=int(z['nc'])//(ids.shape[1]-1)+int(z['nd'])//(ids.shape[1]-1)
ids=ids[start:];r=json.load(open('1000_mix_final128.json'))
class Mixed(Model):
 def stream(self,k):yield from (s if k in selected else m).stream(k)
selected=set()
def meta():return m.bytes+sum(sum(e[3] for e in s.idx[k])-sum(e[3] for e in m.idx[k]) for k in selected)+65536
# Spend at same rate as our repaired candidate, prioritizing first and last layers as in WeightLab 7
cap=(m.bytes+r['layerbytes']+r['head']['bytes'])
for l in (0,15,1,14,2,13,3,12):
 for k,arr in m.idx.items():
  if f'layers.{l}.' in k and len(arr[0][1])==2:
   selected.add(k)
   if meta()>cap:selected.remove(k)
print('target rate',8*cap/m.total,'control rate',8*meta()/m.total,'selected',len(selected),flush=True)
mm=Mixed(num,'mix');h=mm.hidden(ids);loss,acc=score(mm,h,ids)
o=dict(rate=8*meta()/m.total,bytes_bound=meta(),selected=sorted(selected),loss=loss.mean(1).tolist(),acc=acc.mean(1).tolist())
print(np.exp(loss.mean()),float(acc.mean()),flush=True);json.dump(o,open('1b_control.json','w'))

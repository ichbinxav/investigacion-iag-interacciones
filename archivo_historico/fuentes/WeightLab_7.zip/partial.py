from model import *
s=Model(1000,'ref');m=Model(1000,'mix')
class Mixed(Model):
 def stream(self,k):
  yield from (s if k in selected else m).stream(k)
selected=set()
def meta():
 # compact source choice as key flags, upper bound for storing an index with offsets
 return m.bytes+sum(sum(r[3] for r in s.idx[k])-sum(r[3] for r in m.idx[k]) for k in selected)+65536
for l in (0,15,1,14,2,13):
 for k,arr in m.idx.items():
  if f'layers.{l}.' in k and len(arr[0][1])==2:
   selected.add(k)
   if meta()*8>2.75*m.total:selected.remove(k)
print('choice',sorted(selected),meta()*8/m.total,flush=True)
r=Mixed(1000,'mix').eval(np.load('hold.npy')[::4][:8])
r.update(bytes_bound=meta(),bpw_bound=meta()*8/m.total,selected=sorted(selected))
for k in ['bpw','bytes','mode']:r.pop(k)
print(r,flush=True);json.dump(r,open('partial.json','w'))

"""Decode the delivered archives without using the original weights; check permutation and coverage."""
from model import *
for n,mode in [(70,'opt'),(160,'tail'),(410,'tail')]:
 m=Model(n,mode)
 assert np.array_equal(np.sort(m.mapping),np.arange(50304))
 assert m.bytes*8<=2.5*m.total
 assert len(m.idx)==12*m.layers+4
 for key in m.idx:
  size=0
  for i,w in m.stream(key):
   assert i==size and np.isfinite(w).all()
   size+=len(w)
  if 'embed' in key:assert size==50304
 exp=json.load(open(f'{n}_{mode}_test.json'))
 assert m.total==exp['params'] and m.bytes==exp['bytes']
 m.file.close()
 print(n,'decoded',m.total,flush=True)

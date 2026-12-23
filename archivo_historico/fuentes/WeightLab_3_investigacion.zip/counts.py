from model import *
for n in (70,160,410):
 for m in ['g4','nf']:
  v=Model(n,m)
  body=sum(y[3] for k,arr in v.idx.items() if 'embed' not in k for y in arr)
  print(n,m,body,8*body/v.total,v.total*2.5/8-body)

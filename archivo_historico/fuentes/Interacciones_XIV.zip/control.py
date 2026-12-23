from itertools import product
def sim(y,x,k,r,mask):
 l,u=-999,999;c=0
 for i,v in enumerate(y):
  l=max(l-k,x[i]-r);u=min(u+k,x[i]+r)
  ambiguous=l<2<=u
  if mask is None and ambiguous or mask is not None and mask>>i&1:
   l=u=v;c+=1
  elif ambiguous:return 999
 return c
n=0
for y in product(range(4),repeat=5):
 if max(abs(a-b) for a,b in zip(y,y[1:]))>1:continue
 for d in product([-1,1],repeat=5):
  x=[a+b for a,b in zip(y,d)]
  assert sim(y,x,1,1,None)==min(sim(y,x,1,1,m) for m in range(32))
  n+=1
print(n)

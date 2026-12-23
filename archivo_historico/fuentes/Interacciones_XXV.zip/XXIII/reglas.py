"""Lossless factorization of the estimate. No calls to the oracle."""
from adaptive import *
import math
h=np.loadtxt('estimado.csv',skiprows=1,delimiter=',',dtype=int)[:,6].reshape(*dims)
def decode(ix,x):
 return [levels[i][int(t)] for i,t in zip(ix,x)]
def coordinates(ix):
 return list(product(*[range(dims[i]) for i in ix]))
def fit(A,B,K):
 m=h.transpose(A+B+(K,)).reshape(len(coordinates(A)),len(coordinates(B)),dims[K])
 _,a=np.unique(m,axis=0,return_inverse=True)
 _,b=np.unique(m,axis=1,return_inverse=True)
 a,b=a.ravel(),b.ravel()
 z=np.zeros((max(a)+1,max(b)+1,dims[K]),int)
 z[a[:,None],b,:]=m
 assert np.array_equal(z[a[:,None],b,:],m)
 return len(a)+len(b)+z.size,a,b,z
res=[]
for K in range(6):
 for A in combinations([i for i in range(6) if i!=K],2):
  B=tuple(i for i in range(6) if i!=K and i not in A)
  s,a,b,z=fit(A,B,K)
  res.append((s,A,B,K,len(set(a)),len(set(b))))
res.sort()
pd.DataFrame(res,columns='celdas pareja trio libre perfiles_pareja perfiles_trio'.split()).to_csv('particiones.csv',index=False)
s,A,B,K,q,r=res[0]
_,a,b,z=fit(A,B,K)
print(s,A,B,K,q,r,len(res),sum(t[0]==s for t in res))
for g,code,name in [(A,a,'P'),(B,b,'C')]:
 pd.DataFrame([decode(g,x)+[name+str(int(i)+1)] for x,i in zip(coordinates(g),code)],columns=[names[j] for j in g]+[name]).to_csv('mapa_'+name+'.csv',index=False)
pd.DataFrame([['P'+str(i+1),'C'+str(j+1)]+[labels[v] for v in z[i,j]] for i in range(q) for j in range(r)],columns=['P','C']+[names[K]+'_'+t for t in levels[K]]).to_csv('decisiones.csv',index=False)
detail=[]
for row in grid:
 if row[3]!=1:continue
 x=tuple(row);y=tuple(row+[0,0,0,1,0,0])
 if h[x]!=h[y]:
  detail.append([*decode(range(6),x),labels[h[x]],labels[h[y]],'sube' if h[x]<h[y] else 'baja'])
pd.DataFrame(detail,columns=names+['nota_4','nota_more','sentido']).to_csv('cambios_plazas.csv',index=False)
assert len(detail)==34
print(np.unique(h,return_counts=True))

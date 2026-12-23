import numpy as np,json
from scipy.stats import hypergeom
x=np.load('potencia.npy');t=np.load('muestra.npz')['audit']
C=np.zeros(len(t),dtype=int)
for j in range(22): C=2*C+(x[t-j-1]>1000)
ids,inv=np.unique(C>>10,return_inverse=True)
D=json.load(open('pesos.json'))['triples']
N=1234242;n=len(t);B=N-n
def idx(K):
 j=int(hypergeom.ppf(.05/2048,N,K,n))-1
 assert hypergeom.cdf(j,N,K,n)<.05/2048
 return j
j=idx(B//100+1);jl=idx(B*99//100)
print('ranks',j,jl)
def cube(ids):
 M=ids[:,None]*1024+np.arange(1024)
 q=np.array([i for i in range(1024) if i.bit_count()<=3])
 z=M[:,q];v=np.zeros_like(M)
 for e,w in zip(D['edges'],D['weights'][1:]):
  y=w[2]
  for i in e:y=y*(2*((z>>(21-i))&1)-1)
  v[:,q]+=y
 for b in range(10):
  m=q[(q&(1<<b))!=0];v[:,m]-=v[:,m^(1<<b)]
 for b in range(10):
  r=v.reshape(len(ids),-1,2,1<<b);r[:,:,1]+=r[:,:,0]
 return v
v=cube(ids).reshape([len(ids)]+[2]*10)
out=[]
def visit(lo,hi,mask,start):
 dims=[i for i in range(10) if not mask>>i&1]
 ix=(inv,)+tuple((C>>(9-i))&1 for i in dims)
 w=np.sort((hi-lo)[ix]);out.append((mask.bit_count(),mask,w[jl]/2000,w[-j-1]/2000))
 for a,i in enumerate(dims,1):
  if i>=start:visit(lo.min(a),hi.max(a),mask|(1<<i),i+1)
visit(v,v,0,0)
assert len(out)==1024
np.savetxt('subconjuntos.csv',out,delimiter=',',fmt=['%d','%d','%.4f','%.4f'],header='hidden,mask,lower,upper')
for k in range(11):
 u=[z for z in out if z[0]==k];best=min(u,key=lambda r:r[3]);print(k,min(z[2] for z in u),best[3],[i+13 for i in range(10) if best[1]>>i&1])

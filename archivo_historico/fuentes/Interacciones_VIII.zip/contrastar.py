import numpy as np, json, csv, itertools
P=json.load(open('pesos.json'));x=np.load('potencia.npy');t=np.load('muestra.npz')['audit']
C=np.zeros(len(t),dtype=int)
for j in range(12): C=2*C+(x[t-j-1]>1000)
ids,inv=np.unique(C,return_inverse=True)
def pop(m):return m.bit_count()
def cubic(F):
 # Quadratic interpolation of the exact cubic response on the ball of radius 2
 G=F.copy();G[:,[i for i in range(1024) if pop(i)>2]]=0
 for b in range(10):
  m=np.array([i for i in range(1024) if pop(i)<=2 and i&(1<<b)])
  G[:,m]-=G[:,m^(1<<b)]
 for b in range(10):
  a=G.reshape(len(ids),-1,2,1<<b);a[:,:,1]+=a[:,:,0]
 return G
r=[]
for name,d in P.items():
 # Build conditional signed polynomial. A bit 0 means sign -1.
 V=np.zeros((len(ids),1024,3),dtype='i8')
 for e,w in zip(d['edges'],d['weights'][1:]):
  sign=np.ones(len(ids),dtype='i8');key=0
  for i in e:
   if i<12:sign*=2*((ids>>(11-i))&1)-1
   else:key+=1<<(21-i)
  V[:,key]+=sign[:,None]*np.array(w)
 for col,h in enumerate((1,15,60)):
  A=V[:,:,col].copy()
  for m in range(1024):
   if pop(m)%2:A[:,m]*=-1
  # Exact branch and bound. A prefix fixes the lowest bits. Unresolved monomials
  # can contribute at most the sum of their absolute coefficients.
  left=np.abs(A).sum(1)-np.abs(A[:,0]);levels=[(A[:,0:1],left)]
  for b in range(10):
   u=1<<b;Y=A[:,u:2*u].copy()
   left=left-np.abs(Y).sum(1)
   for j in range(b):
    B=Y.reshape(len(ids),-1,2,1<<j)
    l=B[:,:,0].copy();v=B[:,:,1].copy();B[:,:,0]=l+v;B[:,:,1]=l-v
   levels.append((Y,left))
  mi=np.full(len(ids),10**13);ma=-mi
  leaves=np.zeros(len(ids),int)
  def dfs(b,m,I,y):
   if b==10:
    leaves[I]+=1;mi[I]=np.minimum(mi[I],y);ma[I]=np.maximum(ma[I],y);return
   D,R=levels[b+1]
   for s in (1,-1):
    z=y+s*D[I,m];idx=(z-R[I]<mi[I])|(z+R[I]>ma[I])
    if idx.any():dfs(b+1,m+((s<0)<<b),I[idx],z[idx])
  dfs(0,0,np.arange(len(ids)),A[:,0])
  for b in range(10):
   B=A.reshape(len(ids),-1,2,1<<b)
   l=B[:,:,0].copy();v=B[:,:,1].copy();B[:,:,0]=l+v;B[:,:,1]=l-v
  assert (mi==A.min(1)).all() and (ma==A.max(1)).all()
  row=[name,h,len(ids),leaves.sum(),len(ids)*1024,round(leaves.mean(),2),leaves.max()]
  if name=='triples':
   G=cubic(A);mask=[m for m in range(1024) if pop(m)==3]
   rho=abs(A[0,mask]-G[0,mask]).sum()
   assert (abs(A-G).max()<=rho)
   assert (np.ptp(A,axis=1)-np.ptp(G,axis=1)<=rho).all()
   err=np.ptp(A,axis=1)-np.ptp(G,axis=1)
   row.extend([rho/1000,abs(A-G).max()/1000,(err[inv]>0).mean(),err.max()/2000,err.min()/2000])
  r.append(row);print(row,flush=True)
with open('contraste.csv','w') as f:
 w=csv.writer(f);w.writerow('graph h contexts leaves total mean max rho worst_delta fraction_under max_under min_under'.split());w.writerows(r)

"""Finite check of the rank bound and minimum certificate."""
from limites import exact_min
from detectar import rank_bounds,np,pd,es
from minimo import optimal
from itertools import product
def run():
 rng=np.random.default_rng(25)
 rows=[]
 for n in range(2,9):
  patterns=np.array(list(product([0,1],repeat=n)),bool)
  count=spares=0
  for _ in range(250):
   step=rng.integers(1,6,n-1)
   s=np.r_[0,np.cumsum(step)]
   d=abs(s[:,None]-s)
   amp=np.min(d+rng.integers(1,11,n)[None,:],axis=1)
   t=rng.integers(-9,10,n)
   seq=rng.permutation(n)
   r=np.max(rng.integers(-9,10,n)[None,:]-d,axis=1)
   r=np.clip(r,-amp,amp)
   seen=rng.random(n)<.3
   def project(seen):
    l=-amp.copy();u=amp.copy()
    for i in np.flatnonzero(seen):
     l=np.maximum(l,r[i]-d[i]);u=np.minimum(u,r[i]+d[i])
    return l,u
   lo,hi=project(seen)
   # Independent realization test for every binary pattern.
   req=np.where(patterns,t[None,:],lo[None,:])
   q=np.maximum(np.max(req[:,None,:]-d[None,:,:],axis=2),lo)
   ok=np.all((q<=hi)&((q>=t)==patterns),axis=1)
   err=(patterns[ok]!=(t<=0))[:,seq]
   ks=np.max(np.where(err,(~err).cumsum(axis=1),-1),axis=1)
   lower,upper=rank_bounds(lo,hi,t,s,seq)
   assert upper==max(ks) and lower<=min(ks)
   assert exact_min(lo,hi,t,s,seq)==min(ks)
   spares+=int(lower!=min(ks))
   hit,_=optimal(t,r,amp,s)
   for Q in patterns[patterns.sum(1)<len(hit)]:
    l,u=project(Q)
    assert np.any((l<t)&(u>=t))
   count+=1
  rows.append([n,count,spares])
 print(rows)
 pd.DataFrame(rows,columns=['n','problemas','cota_inferior_floja']).to_csv('auditoria_matematica.csv',index=False)
if __name__=='__main__':run()

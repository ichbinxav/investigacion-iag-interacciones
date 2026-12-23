"""Cuánta norma cuadrática de un observable puede conservarse con cuatro sitios."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,csv,json
from functools import reduce
from itertools import product
out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
P=np.array([np.eye(2),[[0,1],[1,0]],[[0,-1j],[1j,0]],np.diag([1,-1])],complex)
B=np.array([np.kron(a,b) for a,b in product(P,repeat=2)])
n=8
sup=np.zeros(4**n,dtype=int)
for i in range(n):sup+=(((np.arange(len(sup))//4**(n-i-1))%4)>0).astype(int)<<i
sizes=np.array([i.bit_count() for i in range(1<<n)])
sets=np.flatnonzero(sizes==4)
assert len(sets)==70
def zeta(w):
 v=w.copy()
 for i in range(n):
    z=v.reshape(-1,2,2**i);z[:,1]+=z[:,0]
 return v
def haar(d,rng):
 q,r=np.linalg.qr(rng.standard_normal((d,d))+1j*rng.standard_normal((d,d)))
 return q*(np.diag(r)/abs(np.diag(r)))[None,:]
def transform(c,i,U):
 M=(B.conj().reshape(16,-1)@(U.conj().T@B@U).reshape(16,-1).T)/4
 assert abs(M.imag).max()<1e-12
 assert np.max(abs(M.T@M-np.eye(16)))<1e-12
 a=np.moveaxis(c,(i,i+1),(0,1))
 return np.moveaxis((M.real@a.reshape(16,-1)).reshape(a.shape),(0,1),(i,i+1))
def dense(c):
 x=c.copy()
 for i in range(n):x=np.tensordot(x,P,axes=(0,0))
 return x.transpose(list(range(0,n*2,2))+list(range(1,n*2,2))).reshape(256,256)
def start():
 c=np.zeros([4]*n)
 c[0,0,0,3,0,0,0,0]=1
 return c
def check():
 rng=np.random.default_rng(998)
 c=start();d=reduce(np.kron,[P[3 if k==3 else 0] for k in range(n)])
 assert np.allclose(d,dense(c))
 for i in [3,2,4,0,1,6]:
    u=haar(4,rng);U=np.kron(np.kron(np.eye(2**i),u),np.eye(2**(n-2-i)))
    c=transform(c,i,u);d=U.conj().T@d@U
 diff=float(abs(dense(c)-d).max())
 assert diff<1e-12
 c=start()
 for j in range(12):
    for i in range(j%2,n-1,2):
       c=transform(c,i,np.kron(haar(2,rng),haar(2,rng)))
 assert np.isclose(np.sum(c.ravel()[sup==8]**2),1)
 return diff
def stats(c):
 w=np.bincount(sup,weights=c.ravel()**2,minlength=1<<n)
 assert abs(w.sum()-1)<1e-11
 v=zeta(w)
 single=[1-v[(1<<n)-1-(1<<i)] for i in range(n)]
 pick=sum(1<<int(i) for i in np.argsort(-np.array(single),kind='stable')[:4])
 best=int(sets[v[sets].argmax()])
 trunc=zeta(w*(sizes<=2))
 approx=int(sets[trunc[sets].argmax()])
 gap=w[sizes>2].sum()
 assert v[best]-v[approx]<=gap+1e-12
 return [v[sets].mean(),v[pick],v[approx],v[best],gap,w@(.8**sizes),pick,approx,best],w
def main():
 diff=check()
 rows=[];examples=[]
 depths=[0,2,4,8,12]
 for seed in range(24):
    rng=np.random.default_rng(20261221+seed)
    c=start()
    for j in range(13):
       if j in depths:
          st,w=stats(c);rows.append([seed,j]+st)
          if seed==0:examples.append(w.tolist())
       if j<12:
          for i in range(j%2,n-1,2):c=transform(c,i,haar(4,rng))
 fields=['azar','individual','pares','optima','cola','p80']
 with open(out/'cuantica.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(['semilla','capas']+fields+['mascara_individual','mascara_pares','mascara_optima']);q.writerows(rows)
 res={}
 for j in depths:
    a=np.stack([r[2:8] for r in rows if r[1]==j])
    res[j]=dict(zip(fields,a.mean(0).tolist()))
    res[j]['mejor_individual']=int((a[:,3]-a[:,1]>1e-10).sum())
    res[j]['mejor_pares']=int((a[:,3]-a[:,2]>1e-10).sum())
 (out/'cuantica.json').write_text(json.dumps(dict(error_max=diff,medias=res,ejemplo=examples),indent=2))
 print(diff,res)
if __name__=='__main__':main()

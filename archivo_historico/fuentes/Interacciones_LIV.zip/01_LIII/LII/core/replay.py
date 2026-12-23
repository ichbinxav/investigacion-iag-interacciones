import os
for t in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[t]='1'
from bound import *
from scipy.fft import dctn
import gzip,io,sys,time,itertools
import pandas as pd,pyarrow.parquet as pq
from PIL import Image
from pathlib import Path
src=Path(sys.argv[1] if len(sys.argv)>1 else '.')
p=pq.read_table(src/'cifar.parquet',columns=['img'])
C=np.stack([np.asarray(Image.open(io.BytesIO(row['bytes'])).convert('L')) for row in p['img'].to_pylist()])
F=np.frombuffer(gzip.open(src/'fashion.gz').read(),np.uint8,offset=16).reshape(-1,28,28)
X=np.concatenate([C,np.pad(F,((0,0),(2,2),(2,2)))])
N,n=len(X),1024
assert X.shape==(20000,32,32)
freq=(np.indices((32,32))**2).sum(0).ravel().argsort(kind='stable')
x=np.empty((N,n))
for a in range(0,N,250):x[a:a+250]=dctn(X[a:a+250]/255.,axes=(1,2),norm='ortho').reshape(-1,n)[:,freq]
del X,F,C,p
rng=np.random.default_rng(520);eps=.002
S=np.array([96,256,448,704]);R=64;alpha=.005/20000/4
e0={};sq={}
for m in [96,256,448,704,1024]:
 e0[m]=np.zeros(N);sq[m]=np.zeros(N)
for a in range(0,N,250):
  noise=rng.uniform(-eps,eps,(250,n))
  for m in e0:
    e0[m][a:a+250]=(noise[:,:m]**2).sum(1)
    sq[m][a:a+250]=(x[a:a+250,m:]**2).sum(1)
A={};start=time.perf_counter()
for k,m in enumerate(S):
 d=n-m
 # mask banks are independent of images. One fresh bank per block of 100; no adaptation to earlier test scores.
 rows=[]
 for a in range(0,N,100):
    Q=np.linalg.qr(rng.standard_normal((d,R)),mode='reduced')[0]
    rows.append(x[a:a+100,m:]@Q)
 y0=np.vstack(rows)
 dz=rng.uniform(-eps,eps,y0.shape)
 y=y0+dz
 z=y.copy();ix=np.argsort(abs(z),axis=1)[:,-4:];np.put_along_axis(z,ix,0.,axis=1)
 past=e0[m];tail=sq[m]
 old=np.sqrt((past+tail)/n)
 updated=np.sqrt(np.maximum(0,(past+tail-(y0*y0).sum(1)+(dz*dz).sum(1))/n))
 # physical simulator verifier of update formula
 v=x[-100:,m:] - y[-100:]@Q.T
 assert np.allclose(updated[-100:]**2,(past[-100:]+(v*v).sum(1))/n)
 for label,vec in dict(plain=old,upd=updated,
        fixed=certify(y,m,n,eps,alpha,update=False),fused=certify(y,m,n,eps,alpha),
        per=certify(y,m,n,eps,.005/4),guard=certify(z,m,n,eps,alpha,update=False,f=4),
        proxy=np.sqrt((np.sum(y*y,axis=1)*d/R)/n)).items():
    A.setdefault(label,[]).append(vec)
A={l:np.stack(a,1) for l,a in A.items()}
print('seconds preparing banks and testing',time.perf_counter()-start,flush=True)
cal=np.arange(1000)
# split conformal, maximum standardized residual across four looks. No training on evaluation images.
scores=(A['upd']/A['proxy']).max(1)
quant=np.sort(scores[cal])[int(np.ceil((len(cal)+1)*.995))-1]
A['conformal']=A['proxy']*quant
full=np.sqrt(e0[n]/n);print('quantile',quant)
summ=[]
with gzip.open('decision.csv.gz','wt') as out:
    first=True
    for tol in [.05,.025,.075]:
        candidates=[]
        for i in range(1,5):
            for t in itertools.combinations(range(4),i):
                _,cost=first_ok(A['fused'][cal][:,t],S[list(t)],n,R,tol)
                candidates.append((cost.mean(),list(t)))
        best=min(candidates)[1];print('tolerance',tol,'selected',S[best])
        for method in ['full','cut448','proxy','fixed','fused','per','guard','conformal','schedule']:
            sel=np.array(best if method=='schedule' else list(range(4)))
            b=A['fused' if method=='schedule' else method][:,sel] if method not in ('full','cut448') else None
            if b is None:
                j=np.full(N,4 if method=='full' else 2);cost=np.full(N,n if method=='full' else 448);upper=np.full(N,eps if method=='full' else np.nan)
            else:
                q,cost=first_ok(b,S[sel],n,R,tol)
                j=np.append(sel,4)[q];upper=np.column_stack([b,np.full(N,eps)])[np.arange(N),q]
            e=A['plain' if method in ('guard','cut448','fixed') else 'upd']
            err=np.column_stack([e,full])[np.arange(N),j]
            for ds,l,h in [('CIFAR',1000,10000),('Fashion',10000,N)]:
                sl=slice(l,h);nb=h-l;st=(j[sl]<4);bad=err[sl]>tol
                extra=1000*n if method in ['schedule','conformal'] and ds=='CIFAR' else 0
                summ.append([ds,tol,method,nb,st.sum(),bad.sum(),(err[sl]>upper[sl]).sum() if b is not None else -1,err[sl].mean(),cost[sl].mean(),cost[sl].max(),1-cost[sl].mean()/n,1-(cost[sl].sum()+extra)/(nb*n)])
                if tol==.05:
                    pd.DataFrame(dict(dataset=ds,i=np.arange(l,h)%10000,method=method,cut=np.append(S,n)[j[sl]],cost=cost[sl],upper=upper[sl],error=err[sl])).to_csv(out,index=False,header=first,float_format='%.9g')
                    first=False
s=pd.DataFrame(summ,columns='dataset tol method size stops wrong bound_violations mean_rmse mean_count worst_count saved saved_charging_cal'.split())
s.to_csv('result.csv',index=False)
print(s[s.tol==.05].to_string(index=False))

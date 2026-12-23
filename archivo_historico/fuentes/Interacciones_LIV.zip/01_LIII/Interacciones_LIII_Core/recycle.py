"""Interacciones LII. Independent audit in orthogonal complement. No label information."""
import os
for t in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[t]='1'
from bound import *
from scipy.fft import dctn
import gzip,io,sys,time
import pandas as pd,pyarrow.parquet as pq
from PIL import Image
from pathlib import Path
src=Path(sys.argv[1] if len(sys.argv)>1 else '.')
N=1024
S=[160,320,480,672]
R=64
eps=.002
alpha=.005/50000/4
cuts=np.array([m+R*(k+1) for k,m in enumerate(S)]+[N])
freq=(np.indices((32,32))**2).sum(0).ravel().argsort(kind='stable')
def load(ds):
    if ds=='Fashion':
        F=np.frombuffer(gzip.open(src/'fashion.gz').read(),np.uint8,offset=16).reshape(-1,28,28)
        return np.pad(F,((0,0),(2,2),(2,2)))
    col='img' if ds=='CIFAR' else 'image'
    p=pq.read_table(src/(ds.lower()+'.parquet'),columns=[col])
    return np.stack([np.asarray(Image.open(io.BytesIO(row['bytes'])).convert('L')) for row in p[col].to_pylist()])
def extend(Q,E):
    for _ in range(2):E=E-Q@(Q.T@E)
    u,v=np.linalg.qr(E,mode='reduced')
    if np.min(np.abs(np.diag(v)))<1e-10:raise RuntimeError('rank')
    return np.column_stack((Q,u))
def design(rng):
    I=np.eye(N);Q=I[:,:0];start=0
    for m in S:
        Q=extend(Q,I[:,start:m])
        Q=extend(Q,rng.standard_normal((N,R)))
        start=m
    Q=extend(Q,rng.standard_normal((N,N-Q.shape[1])))
    assert np.max(abs(Q.T@Q-I))<1e-9
    return Q
def run(read,batchsize,tol):
    # no access to the true signal or quality score; read takes indices of live items and a half-open interval of rows
    if tol<eps:raise ValueError('not certifiable at full acquisition')
    active=np.arange(batchsize);cost=np.zeros(batchsize,int);bounds=np.zeros(batchsize)
    record=np.zeros((batchsize,N));start=0
    for stop in cuts:
        if not len(active):break
        record[active,start:stop]=read(active,start,stop)
        upper=certify(record[active,stop-R:stop],stop-R,N,eps,alpha) if stop<N else np.full(len(active),eps)
        choice=upper<=tol
        cost[active[choice]]=stop;bounds[active[choice]]=upper[choice]
        active=active[~choice];start=stop
    assert (cost>0).all()
    return cost,bounds,record
if __name__=='__main__':
    times=[];result=[]
    for idx,ds in enumerate(['SVHN','CIFAR','Fashion']):
        bank,rnoise=np.random.default_rng(5202+idx),np.random.default_rng(9500+idx)
        X=load(ds);tim=[0.,0.,0.]
        for k in range(1000 if ds=='CIFAR' else 0,len(X),500):
            x=dctn(X[k:k+500]/255.,axes=(1,2),norm='ortho').reshape(-1,N)[:,freq]
            h=len(x);t=time.perf_counter();Q=design(bank);tim[0]+=time.perf_counter()-t
            noise=rnoise.uniform(-eps,eps,x.shape)
            def read(rows,l,r):
                calls[rows]+=r-l
                return x[rows]@Q[:,l:r]+noise[rows,l:r]
            def collect(tol,m,c,u,e):
                result.append(pd.DataFrame(dict(dataset=ds,i=np.arange(k,k+h),tol=tol,method=m,cost=c,upper=u,rmse=e)))
            for tol in [.05,.025,.075]:
                t=time.perf_counter()
                calls=np.zeros(h,int)
                c,u,y=run(read,h,tol)
                if tol==.05:tim[1]+=time.perf_counter()-t
                assert (calls==c).all() and c.max()<=N
                t=time.perf_counter()
                pred=y@Q.T
                if tol==.05:tim[2]+=time.perf_counter()-t
                e=np.sqrt(np.mean((pred-x)**2,axis=1))
                collect(tol,'recycle',c,u,e)
                for m in (448,672,928,1024):
                    z=np.sqrt(((x[:,m:]**2).sum(1)+(noise[:,:m]**2).sum(1))/N)
                    collect(tol,'cut'+str(m),m,eps if m==N else np.nan,z)
        print(ds,len(X),tim,flush=True)
        times.append([ds,*tim])
    df=pd.concat(result);df['bad']=df.rmse>df.tol;df['breach']=df.rmse>df.upper;df['stopped']=df.cost<N
    df.to_csv('recycled.csv.gz',index=False,float_format='%.10g')
    pd.DataFrame(times,columns='dataset design_s read_and_decide_s synthesis_s'.split()).to_csv('timing.csv',index=False)
    s=df.groupby(['dataset','tol','method']).agg(n=('i','size'),mean=('cost','mean'),maximum=('cost','max'),stops=('stopped','sum'),bad=('bad','sum'),breach=('breach','sum'),rmse=('rmse','mean'),worst=('rmse','max')).reset_index()
    s['reduction']=1-s['mean']/N
    s.to_csv('recycle_summary.csv',index=False);print(s[s.tol==.05].to_string(index=False))

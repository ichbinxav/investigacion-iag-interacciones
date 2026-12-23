"""Lossless and worst-error reduction of six empirical predictors on finite grids."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[v]='1'
from pathlib import Path
import numpy as np,math,itertools,csv,json
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.tree import DecisionTreeRegressor
from scipy.stats import rankdata
p=Path(__file__).parent;R=p/'resultados';R.mkdir(exist_ok=True)
K=['power','air','concrete','wine','abalone','bike']
BINS=dict(power=6,air=4,concrete=4,wine=3,abalone=4,bike=3)
CATS=dict(bike={'season':[1,2,3,4],'yr':[0,1],'hr':list(range(24)),'workingday':[0,1],'weathersit':[1,2,3,4]},abalone={'sex':[0,1,2]})
H=10000
def dump(name,rows):
    with open(R/(name+'.csv'),'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def read(k):
    path=p/'datos'/(k+'.csv')
    cols=path.open().readline().strip().split(',')[:-1]
    a=np.loadtxt(path,skiprows=1,delimiter=',');X=a[:,:-1];y=a[:,-1]
    if k in ['bike','air']:
        sep=int(.8*len(a));tr=np.arange(sep);te=np.arange(sep,len(a))
    else:
        group=np.unique(X,axis=0,return_inverse=True)[1].ravel()
        tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=786).split(X,groups=group))
        assert not set(group[tr])&set(group[te])
    M=np.zeros(X.shape,dtype='i2')
    cuts={};shape=[]
    for i,c in enumerate(cols):
        if c in CATS.get(k,{}):
            u=CATS[k][c]
            assert set(X[:,i])<=set(u)
            M[:,i]=np.searchsorted(u,X[:,i]);cuts[c]=dict(levels=u);shape.append(len(u))
        else:
            b=BINS[k];V=X[tr,i]
            u=np.unique(np.quantile(V,np.arange(1,b)/b,method='inverted_cdf'));u=u[u<max(V)]
            M[:,i]=np.searchsorted(u,X[:,i],side='left')
            cuts[c]=dict(right_endpoints=u.tolist());shape.append(len(u)+1)
    return X,y,tr,te,M,tuple(shape),cols,cuts
def subsets(n,k):return [sum(1<<j for j in c) for c in itertools.combinations(range(n),k)]
def idx(mask,n):return [i for i in range(n) if (mask>>i)&1]
def labels(mask,cols):return [cols[i] for i in idx(mask,len(cols))]
def width_table(ymin,ymax):
    n=ymin.ndim;tot=(1<<n)-1;out=np.zeros(1<<n,dtype=np.int64)
    # Enumerate sets by removing variables in increasing order. Axes move after removal.
    def tree(lo,hi,mask,start):
        out[mask]=max(0,int(np.max(hi-lo)))
        a=idx(mask,n)
        for ax,i in enumerate(a):
            if i>=start:tree(np.min(lo,axis=ax),np.max(hi,axis=ax),mask^(1<<i),i+1)
    tree(ymin,ymax,tot,0)
    return out
def noisy(w,n,lost):
    a=w.copy()
    for _ in range(lost):
        b=a.copy()
        for i in range(n):
            sel=np.arange(1<<n);b=np.maximum(b,a[sel&~(1<<i)])
        a=b
    return a
def mapp(f,m):
    hide=tuple(i for i in range(f.ndim) if not m>>i&1)
    return f.min(axis=hide,keepdims=True)+f.max(axis=hide,keepdims=True)
def limits(maps,n,target):
    v=np.flatnonzero(maps<=target)
    if not len(v):return None
    size=min(int(m).bit_count() for m in v)
    winners=[int(m) for m in v if int(m).bit_count()==size]
    m=min(winners,key=lambda m:(maps[m],m))
    core=int(np.bitwise_and.reduce(winners))
    return dict(k=size,mask=m,sets=len(winners),core=core,width=int(maps[m]))
def signed(F,names):
    rows=[]
    for i,j in itertools.combinations(range(F.ndim),2):
        if set([names[i],names[j]])&{'season','sex'}:continue
        v=np.diff(np.diff(F,axis=i),axis=j)
        rows.append(dict(a=names[i],b=names[j],positive=int((v>0).sum()),negative=int((v<0).sum()),zero=int((v==0).sum()),
            low=int(v.min()),high=int(v.max())))
    return rows
def stats(v):return {'mae':float(abs(v).mean()),'max':float(abs(v).max()),'rmse':float(np.sqrt(np.mean(v**2)))}
def witness(F,m):
    hide=tuple(i for i in range(F.ndim) if not m>>i&1)
    V=F.max(axis=hide,keepdims=True)-F.min(axis=hide,keepdims=True)
    t=np.unravel_index(V.argmax(),V.shape)
    I=tuple(int(t[j]) if m>>j&1 else slice(None) for j in range(F.ndim))
    z=F[I]
    def pt(k):
        a=iter(np.unravel_index(k,z.shape));return tuple(int(next(a)) if j in hide else int(t[j]) for j in range(F.ndim))
    a=pt(z.argmin());b=pt(z.argmax())
    return a,b,int(F[a]),int(F[b])
def run(k):
    X,y,tr,te,A,shape,names,cuts=read(k);n=len(names);N=(1<<n)-1
    tree=RandomForestRegressor(n_estimators=101,random_state=554,n_jobs=1,min_samples_leaf=max(5,int(np.ceil(.01*len(tr)))),max_features=1.)
    tree.fit(A[tr],y[tr])
    grid=np.indices(shape,dtype=np.int16).reshape(n,-1).T
    F=np.rint(tree.predict(grid)*H).astype('i8').reshape(shape)
    rows=tuple(A[te].T)
    pred=F[rows]/H
    assert np.max(np.abs(pred-tree.predict(A[te])))<=.0000501
    train_y=np.rint(y[tr]*H).astype('i8')
    span=int(np.subtract(*np.quantile(train_y,[.9,.1],method='inverted_cdf')))
    assert span>0
    target=2*span//10
    width=width_table(F,F)
    lost=noisy(width,n,1);wrong=noisy(width,n,2)
    lo=np.full(shape,10**13,dtype='i8');hi=-lo
    yy=np.rint(y*H).astype('i8')
    np.minimum.at(lo,tuple(A.T),yy);np.maximum.at(hi,tuple(A.T),yy)
    raw=width_table(lo,hi)
    sizes=[subsets(n,s) for s in range(n+1)]
    curve=[];T={};W=[]
    for name,mapv in [('model',width),('missing1',lost),('corrupt1',wrong),('observed',raw)]:
        T[name]=limits(mapv,n,target)
        for size,v in enumerate(sizes):
            m=min(v,key=lambda x:(mapv[x],x));e=int(mapv[m])
            row=dict(dataset=k,case=name,k=size,minimum=e/(2*H),pct=100*e/(2*span),mask=m,names=' '.join(labels(m,names)))
            if name=='model':
                w=mapp(F,m)
                reduced=np.broadcast_to(w,F.shape)[rows]/(2*H)
                assert abs(reduced-pred).max()<=e/(2*H)+1e-10
                row.update(holdout_mae=float(np.mean(abs(reduced-y[te]))),holdout_agreement_mae=float(np.mean(abs(reduced-pred))))
            else:row.update(holdout_mae='',holdout_agreement_mae='')
            curve.append(row)
    choose=T['model'];m=choose['mask'];s=choose['k']
    imp=sorted(range(n),key=lambda j:-tree.feature_importances_[j])
    baseline=sum(1<<i for i in imp[:s])
    w=mapp(F,m)
    reduced=np.broadcast_to(w,F.shape)[rows]/(2*H)
    for u in (sizes[s-1] if s else []):
        a,b,v0,v1=witness(F,u);assert v1-v0>target and v1-v0==width[u]
        W.append(dict(dataset=k,mask=u,low_point=' '.join(map(str,a)),high_point=' '.join(map(str,b)),low_int=v0,high_int=v1))
    # A predictor for real measurements is imperfect even when compression is exact.
    med=float(np.median(y[tr]))
    val=np.abs(pred-y[te])
    info=dict(dataset=k,features=names,cuts=cuts,shape=shape,grid=int(F.size),tr=len(tr),te=len(te),n=n,unit=H,
              scale=span/H,tolerance=span/(10*H),optimal=T,raw_floor=int(raw[N])/(2*H),
              chosen=labels(m,names),common=labels(choose['core'],names),worst=choose['width']/(2*H),
              previous=int(width[sizes[s-1]].min())/(2*H) if s else None,
              median=stats(y[te]-med),full=stats(pred-y[te]),reduced=stats(reduced-y[te]),diff=stats(reduced-pred),
              baseline=labels(baseline,names),baseline_max=int(width[baseline])/(2*H),signed=signed(F,names),
              scale_curves={str(z):limits(width,n,2*span*z//100) for z in [0,1,2,5,10,15,20,25,30]})
    (R/(k+'.json')).write_text(json.dumps(info,indent=2))
    np.savez_compressed(R/(k+'.npz'),full=F,inputs=A,train=tr,test=te,target=yy,width=width,missing1=lost,corrupt1=wrong,observed=raw,reconstruction=w,importance=tree.feature_importances_)
    print(k,len(tr),len(te),F.size,info['tolerance'],info['chosen'],info['previous'],info['worst'],info['raw_floor'],round(info['full']['mae'],4),round(info['reduced']['mae'],4),flush=True)
    return info,curve,W
if __name__=='__main__':
    allinfo=[];allcurves=[];evidence=[]
    for k in K:
        a,c,w=run(k);allinfo.append(a);allcurves+=c;evidence+=w
    dump('fronteras',allcurves);dump('testigos',evidence)

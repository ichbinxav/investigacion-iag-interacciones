import numpy as np,glob,csv,time,os
from scipy.io import loadmat
from scipy.ndimage import uniform_filter
from scipy.stats import rankdata
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.metrics import average_precision_score,roc_auc_score
from sklearn.covariance import LedoitWolf
def robust(x):
 bg=x
 for j in range(4):
    mu=bg.mean(0);C=np.cov(bg.T);C.flat[::len(C)+1]+=np.trace(C)/len(C)*.001
    u=(x-mu)@np.linalg.inv(np.linalg.cholesky(C)).T
    s=(u*u).sum(1)
    bg=x[s<=np.quantile(s,.95)]
 return s,u
def compare(cube):
 h,w,d=cube.shape;x=cube.reshape(-1,d)
 t=time.perf_counter()
 s,u=robust(x)
 def ring(k):return uniform_filter(u.reshape(h,w,d),size=(k,k,1)).reshape(-1,d)*k*k
 local=np.sum((u-(ring(13)-ring(5))/144)**2,axis=1)
 yield 'XLVIII',.5*np.log1p(s)+.5*np.log1p(local)
 yield 'trimRX',s
 yield 'LedoitWolf',LedoitWolf().fit(x).mahalanobis(x)
 yield 'iForest',-IsolationForest(n_estimators=100,random_state=48).fit(x).score_samples(x)
 lof=LocalOutlierFactor(n_neighbors=20);lof.fit(x)
 yield 'LOF',-lof.negative_outlier_factor_
 try:
    import spectral
    yield 'SPy_RX',spectral.rx(cube).ravel()
 except Exception as e: print(e)
 try:
    from pyod.models.ecod import ECOD
    yield 'ECOD',ECOD().fit(x).decision_scores_
 except Exception as e:print(e)
with open('scores.csv','w') as f:
 w=csv.writer(f);w.writerow(['scene','N','positive','bands','mode','method','AP','auc','hits1pct','seconds'])
 for file in sorted(glob.glob('mats/*.mat')):
    a=loadmat(file);y=a['map'].ravel()>0;d=a['data'].shape[-1]
    for mode,c in [('half',a['data'][:,:,1::2]),('full',a['data'])]:
        t=time.perf_counter()
        for k,r in compare(c.astype(float)):
            secs=time.perf_counter()-t
            w.writerow([os.path.basename(file),len(y),sum(y),c.shape[-1],mode,k,average_precision_score(y,r),roc_auc_score(y,r),sum(y[np.argsort(-r)[:len(y)//100]]),secs]);f.flush();t=time.perf_counter()
    print(file,flush=True)

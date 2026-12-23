from common import *
with open('variants.csv','w') as f:
 w=csv.writer(f);w.writerow(['scene','method','AP','auc','hits1pct'])
 for file in sorted(glob.glob('mats/*.mat')):
    a=loadmat(file);y=a['map'].ravel()>0;cube=a['data'][:,:,1::2].astype(float)
    h,b,d=cube.shape;x=cube.reshape(-1,d)
    s,u=robust(x)
    def ring(k):return uniform_filter(u.reshape(h,b,d),size=(k,k,1)).reshape(-1,d)*k*k
    local=np.sum((u-(ring(13)-ring(5))/144)**2,axis=1)
    r=.5*np.log1p(s)+.5*np.log1p(local)
    # Spatial context and residual contrast, no use of GT
    def smooth(k):return uniform_filter(r.reshape(h,b),size=k).ravel()
    for name,p in [('context',r+.6*smooth(3)-.6*smooth(15)),('contrast',r-smooth(15)),('local',local)]:
        w.writerow([os.path.basename(file),name,average_precision_score(y,p),roc_auc_score(y,p),sum(y[np.argsort(-p)[:len(y)//100]])]);f.flush()

from common import *
import spectral
with open('extra.csv','w') as f:
 w=csv.writer(f);w.writerow(['scene','method','AP','auc','hits1pct'])
 for file in sorted(glob.glob('mats/*.mat')):
    a=loadmat(file);y=a['map'].ravel()>0;cube=a['data'][:,:,1::2].astype(float)
    h,b,d=cube.shape;x=cube.reshape(-1,d)
    for name,p in [('RX',spectral.rx(cube).ravel()),('trim',robust(x)[0]),('LW',LedoitWolf().fit(x).mahalanobis(x))]:
        r=np.log1p(p);t=r-uniform_filter(r.reshape(h,b),size=15).ravel()
        w.writerow([os.path.basename(file),name+'-contrast',average_precision_score(y,t),roc_auc_score(y,t),sum(y[np.argsort(-t)[:len(y)//100]])]);f.flush()

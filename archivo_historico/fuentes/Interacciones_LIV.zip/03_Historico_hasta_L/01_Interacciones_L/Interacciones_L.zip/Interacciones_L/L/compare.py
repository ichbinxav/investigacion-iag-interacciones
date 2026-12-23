from common import *
from pathlib import Path
with open('imaging.csv','w') as f:
 w=csv.writer(f);w.writerow(['scene','method','n','bands','positive','AP','auc','hits1pct'])
 for tag in ['HYDICE','Salians']:
    a=loadmat('JLSAE-main/data/'+tag+'.mat');y=a['map'].ravel()>0;cube=a['data'][:,:,1::2].astype(float)
    h,b,d=cube.shape;x=cube.reshape(-1,d)
    s,u=robust(x)
    def ring(k):return uniform_filter(u.reshape(h,b,d),size=(k,k,1)).reshape(-1,d)*k*k
    local=np.sum((u-(ring(13)-ring(5))/144)**2,axis=1)
    def high(r):return r-uniform_filter(r.reshape(h,b),size=15).ravel()
    r=high(.5*np.log1p(s)+.5*np.log1p(local))
    scores={'Interacciones':r,'LW-contrast':high(np.log1p(LedoitWolf().fit(x).mahalanobis(x)))}
    for path in [Path('dfan_'+tag+'.npy'),Path('JL_'+tag+'.mathalf.npz')]:
        if path.exists():scores[path.name.split('_')[0]]=np.load(path).ravel() if path.suffix=='.npy' else np.load(path)['score'].ravel()
    for name,p in scores.items():
        w.writerow([tag,name,len(y),d,sum(y),average_precision_score(y,p),roc_auc_score(y,p),sum(y[np.argsort(-p)[:len(y)//100]])])
    np.savez_compressed('map_'+tag+'.npz',**scores)

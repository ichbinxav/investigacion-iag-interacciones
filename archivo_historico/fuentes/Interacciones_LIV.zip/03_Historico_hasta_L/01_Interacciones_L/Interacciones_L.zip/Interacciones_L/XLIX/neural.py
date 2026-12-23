from common import *
import torch
from pyod.models.auto_encoder import AutoEncoder
torch.set_num_threads(2)
with open('neural.csv','w') as f:
 w=csv.writer(f);w.writerow(['scene','method','AP','auc','hits1pct','seconds'])
 for file in sorted(glob.glob('mats/*.mat')):
    a=loadmat(file);y=a['map'].ravel()>0;cube=a['data'][:,:,1::2].astype(float)
    h,b,d=cube.shape;x=cube.reshape(-1,d)
    t=time.perf_counter();p=AutoEncoder(epoch_num=10,batch_size=256,device='cpu',random_state=49,verbose=0).fit(x).decision_scores_
    elapsed=time.perf_counter()-t
    def high(r):return r-uniform_filter(r.reshape(h,b),size=15).ravel()
    t=time.perf_counter();s,u=robust(x)
    def ring(k):return uniform_filter(u.reshape(h,b,d),size=(k,k,1)).reshape(-1,d)*k*k
    local=np.sum((u-(ring(13)-ring(5))/144)**2,axis=1)
    r=high(.5*np.log1p(s)+.5*np.log1p(local))
    for name,v,dt in [('XLVIII',r,time.perf_counter()-t),('PyOD-AE',p,elapsed),('AE-context',high(np.log1p(p)),elapsed)]:
        w.writerow([os.path.basename(file),name,average_precision_score(y,v),roc_auc_score(y,v),sum(y[np.argsort(-v)[:len(y)//100]]),dt]);f.flush()

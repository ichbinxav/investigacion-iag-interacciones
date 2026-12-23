from photons import *
from certify import masks
from skimage.restoration import denoise_tv_chambolle
ids,A=masks()
# Walsh row sign changes give sequency
changes=(np.diff(H,axis=1)!=0).sum(1);seq=changes.argsort()
rng=np.random.default_rng(48)
plans={'full':np.arange(256),'bent':ids,'low':seq[:120],'random':np.r_[0,rng.choice(np.arange(1,256),119,replace=False)]}
with open('optical.csv','w') as f:
 w=csv.writer(f);w.writerow(['channel','bg','fl','method','reads','rmse','tv'])
 for ch in [0,1]:
    for (bg,fl),rec in sorted(data.items()):
        x=np.stack([rec[i][:,ch] for i in range(1,11)])
        for k,ii in plans.items():
            img=np.flipud((H[:,ii]@x[:,ii].mean(0)).reshape(16,16,order='F'))
            sigma=(np.sum(x[:,ii].var(axis=0,ddof=1))/len(x))**.5
            tv=denoise_tv_chambolle(img,weight=.65*sigma)
            def loss(v):return np.sqrt(np.mean((scale(v)-gt)**2))
            w.writerow([ch,bg,fl,k,20*len(ii),loss(img),loss(tv)])

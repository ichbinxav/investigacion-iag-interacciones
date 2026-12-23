from photons import *
from certify import masks
from skimage.restoration import denoise_tv_chambolle
ids,A=masks()
# Walsh row sign changes give sequency
changes=(np.diff(H,axis=1)!=0).sum(1);seq=changes.argsort()
rng=np.random.default_rng(48)
plans={'full':np.arange(256),'bent':ids,'low':seq[:120],'random':np.r_[0,rng.choice(np.arange(1,256),119,replace=False)]}
# search invertible binary reindexings and all shifts preserving DC
q=np.array([((i>>4)&(i%16)).bit_count()%2 for i in range(256)])
R=np.arange(256)
train=sorted(data)[::4];test=sorted(set(data)-set(train))
a=(H[::-1] if False else H).reshape(256,16,16);sx=(np.diff(a,axis=1)!=0).sum((1,2))//16;sy=(np.diff(a,axis=2)!=0).sum((1,2))//16;plans['cake']=np.argsort((1+sx)*(1+sy),kind='stable')[:120];plans['radial']=np.argsort(sx*sx+sy*sy,kind='stable')[:120]
P=[]
for j in range(80):
 if j:
    R=np.arange(256)
    for _ in range(35):
        b,c=rng.choice(8,2,replace=False);R=R^(((R>>b)&1)<<c)
 P.extend(R[ids^s] for s in ids)
P=np.stack(P)
with open('planar.csv','w') as f:
 w=csv.writer(f);w.writerow(['channel','bg','fl','method','rmse','tv','mu'])
 for ch in [0,1]:
    def get(key):return np.stack([data[key][i][:,ch] for i in range(1,11)])
    signals=np.stack([get(k).mean(0) for k in train])
    signals[:,0]=0
    power=(signals**2/np.sum(signals**2,axis=1,keepdims=True)).mean(0)
    best=P[np.argmax(power[P].sum(1))]
    np.savetxt('chosen%d.txt'%ch,best,fmt='%i')
    for key in test:
        x=get(key)
        for k,ii in {**plans,'chosen':best}.items():
            V=H[ii]
            mu=np.max(abs(V.T@V/len(ii)-np.eye(256)))
            if k=='chosen':assert mu<1/15+1e-8 and 0 in ii
            img=np.flipud((V.T@x[:,ii].mean(0)).reshape(16,16,order='F'))
            sigma=(np.sum(x[:,ii].var(axis=0,ddof=1))/len(x))**.5
            tv=denoise_tv_chambolle(img,weight=.65*sigma)
            def loss(v):return np.sqrt(np.mean((scale(v)-gt)**2))
            w.writerow([ch,*key,k,loss(img),loss(tv),mu])

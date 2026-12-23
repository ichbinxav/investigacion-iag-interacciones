from init import *
d=u.astype('d')
d/=np.linalg.norm(d)
D=W.astype('d');m=D.mean(0)
a=(D-m)@d
R=D-m-a[:,None]*d
U=np.linalg.eigh(R.T@R)[1][:,::-1]
F=R@U
x=[]
for data in [np.load(iv/'fresh.npy'),np.load(iv/'audit.npy')]:
 for seq in data:
    for j in range(16):v=red.step(seq[j],j)
    x.append(v)
x=np.stack(x).astype('d')
h=x@d;v=x-h[:,None]*d;z=v@U
scores=D@x.T;t=np.partition(scores,-3,axis=0)[-3]
origin=(D@d)[:,None]*h+m@v.T
for p in (192,256,320,384,448,512):
 for b,k in [(2,1.0),(3,.59),(4,.34)]:
    A=F[:,:p]; step=np.linalg.norm(A,axis=1,keepdims=True)*k/np.sqrt(p)
    r=2**(b-1);q=np.clip(np.floor(A/step),-r,r-1)
    G=(q+.5)*step
    err=np.linalg.norm(A-G,axis=1)
    err2=np.linalg.norm(F[:,p:],axis=1)
    upper=origin+G@z[:,:p].T+np.outer(err,np.linalg.norm(z[:,:p],axis=1))+np.outer(err2,np.linalg.norm(z[:,p:],axis=1))
    print(p,b,np.mean(upper>=t),p*b/8+256*np.mean(upper>=t))

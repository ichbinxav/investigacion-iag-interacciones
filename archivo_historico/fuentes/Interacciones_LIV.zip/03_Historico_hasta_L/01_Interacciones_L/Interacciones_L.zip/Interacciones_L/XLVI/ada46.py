"""Exploratory merging. Grayscale and published assignment only for mask design."""
import sys,time,numpy as np,scipy.io as io,scipy.sparse as sp,scipy.spatial.distance as sd,resource
from scipy.cluster.hierarchy import linkage,cut_tree
t=time.perf_counter()
a=io.loadmat(sys.argv[1]);g=a['gs'].astype(float).reshape(-1,1);y=a['ir'].astype(float).reshape(-1,162)
lab=np.load(sys.argv[2])['labels'].reshape(-1)
def matrix(l):
 m=sp.coo_matrix((np.ones(len(l)),(l,np.arange(len(l)))),shape=(l.max()+1,len(l))).tocsr()
 return sp.diags(1/np.asarray(m.sum(1)).ravel())@m
def report(code,k,p):
 err=np.mean((p-y)**2)**.5
 angle=np.degrees(np.mean(np.arccos(np.clip((p*y).sum(1)/np.maximum(np.linalg.norm(p,axis=1)*np.linalg.norm(y,axis=1),1e-14),-1,1))))
 print(k,code,err,angle,flush=True)
A=matrix(lab);u=A@g
r=np.array(np.unravel_index(np.arange(len(lab)),(120,120))).T
f=np.c_[A@r/120,(u-u.mean())/u.std()*.3]
merges=cut_tree(linkage(f,method='ward'),n_clusters=189).ravel()
# Use nonnegative measurements, held constant across reconstruction alternatives.
for l in (lab,merges[lab]):
 M=matrix(l);k=M.shape[0]
 v=M@y;h=M@g
 beta=np.linalg.lstsq(np.c_[h,np.ones(k)],v,rcond=None)[0][:1]
 base=v[l]
 report('mean',k,base)
 p=base+(g-h[l])@beta
 report('XLV',k,p)
 # Smooth within-region residual fields with grayscale-aware graph, reproject each step.
 i=np.arange(len(l));a0=i.reshape(120,120)
 edge=np.vstack([np.c_[a0[:-1].ravel(),a0[1:].ravel()],np.c_[a0[:,:-1].ravel(),a0[:,1:].ravel()]])
 d=abs(g[edge[:,0]]-g[edge[:,1]]).ravel()
 w=.015+np.exp(-d/(.22*g.std()))
 W=sp.coo_matrix((w,edge.T),shape=(len(i),len(i))).tocsr()
 W=W+W.T
 L=sp.diags(W.sum(1).A.ravel())-W
 res=p-g@beta
 for _ in range(32):
    res-=.12*(L@res)
    res+=((v-h@beta)-M@res)[l]
 pred=res+g@beta;assert np.max(abs(M@pred-v))<1e-6
 report('XLVI',k,pred)
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)

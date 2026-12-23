from photons import *
from skimage.restoration import denoise_tv_chambolle
from time import perf_counter as clock
from scipy.linalg import hadamard
import resource
H=hadamard(256).astype(float)
train=sorted(data)[::4];test=sorted(set(data)-set(train))
a=H.reshape(256,16,16);sx=(np.diff(a,axis=1)!=0).sum((1,2))//16;sy=(np.diff(a,axis=2)!=0).sum((1,2))//16
cake=np.argsort((1+sx)*(1+sy),kind='stable')
radial=np.argsort(sx*sx+sy*sy,kind='stable')
def dist(ii):
 s=H[ii].sum(0)[1:]
 return int((len(ii)-np.max(abs(s)))/2)
def optimize(P,m):
 # maximize power over Walsh frequencies subject to pair distances via MILP
 from scipy.optimize import milp,Bounds,LinearConstraint
 d=9
 bounds=Bounds(0,1)
 B=np.vstack([np.ones(256),H[:,1:].T])
 res=milp(-P,integrality=np.ones(256),bounds=bounds,constraints=LinearConstraint(B,np.r_[m,np.full(255,2*d-m)],np.r_[m,np.full(255,m-2*d)]),options={'time_limit':5})
 if res.x is None:raise RuntimeError(res.message)
 ids=np.flatnonzero(res.x>.5)
 assert dist(ids)>=9 and len(ids)==m
 return ids,res.mip_gap
def measure(x,ii):
 z=x[:,ii];s=z.mean(0)
 img=np.flipud((H[ii].T@s).reshape(16,16,order='F'))
 sigma=(np.sum(z.var(axis=0,ddof=1))/len(z))**.5
 tv=denoise_tv_chambolle(img,weight=.65*sigma)
 return img,tv
def loss(v):return np.sqrt(np.mean((scale(v)-gt)**2))

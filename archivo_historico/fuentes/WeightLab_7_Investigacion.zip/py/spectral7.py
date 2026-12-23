"""Test whether correction gains have consistent directions across layers."""
import numpy as np,json
rng=np.random.default_rng(753)
def stats(X):
 G=X@X.T
 d=np.linalg.eigvalsh(G).clip(0)
 p=d/d.sum()
 return [float(p[-1]),float(p[-4:].sum()),float(1/(p@p))]
out={}
for tag in ['70_pkg25','1000_mix']:
 X=np.load(tag+'_joint_uv.npy')
 # normalize after centering each row so that a single branch cannot dominate by scale
 for j,branch in enumerate(['attention','mlp']):
    Z=X[j::2].copy()
    Z-=Z.mean(1,keepdims=True)
    Z/=np.linalg.norm(Z,axis=1,keepdims=True)
    observed=stats(Z)
    ref=np.array([stats(np.vstack([rng.permutation(x) for x in Z])) for i in range(499)])
    r=dict(observed=observed,shuffle_mean=ref.mean(0).tolist(),shuffle975=np.quantile(ref,.975,axis=0).tolist(),p_top1=float((1+(ref[:,0]>=observed[0]).sum())/500))
    out[tag+branch]=r;print(tag,branch,r)
json.dump(out,open('spectral7.json','w'),indent=2)

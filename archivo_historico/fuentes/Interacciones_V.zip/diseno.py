"""Minimum joint binary label and reference design. Fault simulations on held-out profiles."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
from pathlib import Path
import numpy as np,csv,json,itertools
from scipy.optimize import milp,LinearConstraint,Bounds
p=Path(__file__).parent;R=p/'resultados'
def joint(D,H,t,k):
    n=len(D);floor=2*t+1
    # Bit complements induce the same split, so fix the first bit of each column to 0.
    cuts=np.array([[0]+list(z) for z in itertools.product((0,1),repeat=n-1)][1:])
    sep=cuts[:,:,None]!=cuts[:,None,:]
    G=D.T[:,:,None]+D[:,None,:]  # [anchor, x, y]
    M=np.concatenate([G<=H,sep]).reshape(n+len(cuts),-1).T.astype(int)
    obj=np.r_[np.zeros(n),np.ones(len(cuts))]
    constraints=[LinearConstraint(M,floor,np.inf),LinearConstraint(1-obj,k,k)]
    r=milp(obj,integrality=1,bounds=Bounds(0,1+(floor-1)*obj),constraints=constraints,options={'mip_rel_gap':0})
    if r.status==2:return None
    assert r.success and r.mip_gap==0
    z=np.rint(r.x).astype(int);assert (M@z>=floor).all() and z[:n].sum()==k
    A=np.flatnonzero(z[:n]);code=cuts.repeat(z[n:],axis=0).T
    dist=np.sum(code[:,None,:]!=code[None,:,:],axis=2)
    assert np.all(dist+(G[A]<=H).sum(0)>=floor)
    E=max(int(e) for ix,e in np.ndenumerate(np.take_along_axis(np.sort(G[A],axis=0),np.maximum(0,2*t-dist)[None],axis=0)[0]) if dist[ix]<=2*t)
    return A,code,E
def intervals(Y,A,D,t,Z):
    # This implementation uses only the readings Z and the candidate state labels.
    up=np.sort(Z[:,None,:]+D[None,:,A],axis=2)
    lo=np.sort(Z[:,None,:]-D.T[None,:,A],axis=2)[:,:,::-1]
    return lo,up
def stress(Y,D,A,C,t,slack,E):
    # Monotonicity in each reference makes single minimum and maximum replacements exhaustive.
    hamming=(C[:,None,:]!=C[None,:,:]).sum(2)
    Z=Y[:,A]
    lo,up=intervals(Y,A,D,t,Z)
    def err(lo,up,dist):
        out=np.zeros_like(Y)
        for x in range(len(C)):
            keep=np.flatnonzero(dist[x]<=t)
            b=t-dist[x,keep]
            out[:,x]=lo[:,keep,b].min(1)+up[:,keep,b].max(1)
        return abs(out-2*Y)
    clean=err(lo,up,hamming);worst=clean.copy()
    if t:
        assert t==1
        for bit in range(C.shape[1]):
            alt=C.copy();alt[:,bit]^=1
            worst=np.maximum(worst,err(lo,up,(alt[:,None,:]!=C[None,:,:]).sum(2)))
        assert (abs(Z).max()+2*abs(D).max())<1000000
        for i in range(len(A)):
            for boundary in [-1000000,1000000]:
                changed=Z.copy();changed[:,i]=boundary
                L,U=intervals(Y,A,D,t,changed)
                worst=np.maximum(worst,err(L,U,hamming))
    assert np.all(worst<=E+2*slack[:,None])
    def metrics(errors):
        return dict(mae=float(errors.mean()/2000),maximum=float(errors.max()/2000),
         in_max=float(errors[slack==0].max()/2000),exceeds_bound_times=int((errors>E).any(1).sum()),
         exceeds_4_5_times=int((errors>9000).any(1).sum()),exceeds_4_5_pairs=int((errors>9000).sum()))
    return dict(observed=metrics(clean),worst_single_fault=metrics(worst))
def main():
    H=9000
    r=json.loads((R/'habitaciones.json').read_text());zone=r['zones'];D=np.asarray(r['D'])
    Y=np.loadtxt(p/'datos/temperaturas.csv',delimiter=',',usecols=range(1,9),skiprows=1+r['train'],dtype='i8')
    slack=np.amax(Y[:,:,None]-Y[:,None,:]-D,axis=(1,2))
    out=[]
    for t in (0,1):
        for k in range(1+2*t,9):
            c=joint(D,H,t,k)
            if c is None:continue
            b=c[1].shape[1]
            # Among equal-bit designs minimize the guaranteed error, without test feedback.
            v=sorted(set((D.T[:,:,None]+D[:,None,:]).ravel().tolist()))
            low=-1;high=v.index(c[2])
            while high>low+1:
                mid=(high+low)//2
                temp=joint(D,v[mid],t,k)
                if temp is None or temp[1].shape[1]>b:low=mid
                else:high=mid;c=temp
            A,C,E=c
            assert E==v[high]
            a=dict(t=t,sensors=k,bits=C.shape[1],tolerance=H/2000,bound=E/2000,
             anchors=[zone[i] for i in A],code=[''.join(map(str,row)) for row in C],
             **stress(Y,D,A,C,t,slack,E))
            print(a,flush=True);out.append(a)
    (R/'conjunto.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()

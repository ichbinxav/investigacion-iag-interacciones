"""Independent check of minimax formula by full failure patterns, two-copy graphs and LP."""
from pathlib import Path
import numpy as np,json,itertools
from scipy.optimize import linprog
p=Path(__file__).parent
def check():
    rng=np.random.default_rng(905)
    count=dict(instances=0,negative_bounds=0,comparisons=0,pairs_of_patterns=0,linear_programs=0,
               transcripts=0,diameters_with_state_only_or_mixed_effect=0,discrepancies=0)
    for it in range(600):
        n=int(rng.integers(2,7));m=n+1
        q=int(rng.integers(1,6));r=int(rng.integers(1,5));t=it%3
        X=rng.integers(-4,5,(int(rng.integers(2,9)),m))+rng.integers(-8,9,m)
        X-=X[:,[-1]]
        D=(X[:,:,None]-X[:,None,:]).max(0)
        A=rng.integers(n,size=q);eta=rng.integers(3,size=q)
        # Intervals model ordinary errors on state and reference readings.
        V=rng.integers(6,size=(n,r));W=rng.integers(2,size=(n,r))
        disj=np.abs(V[:,None,:]-V[None,:,:])>W[:,None,:]+W[None,:,:]
        s=disj.sum(2)
        G=D[:n,A,None]+D[None,A,:n]+2*eta[None,:,None]
        origin=D[:n,-1,None]+D[None,-1,:n]
        maps=np.sort(np.concatenate([G,np.broadcast_to(origin[:,None,:],(n,2*t+1,n))],axis=1),axis=1)
        closed=np.take_along_axis(maps,np.maximum(2*t-s,0)[:,None,:],axis=1)[:,0,:]
        closed=np.where(s>2*t,-np.inf,np.minimum(closed,origin))
        if (closed<np.minimum(origin,maps[:,2*t,:])).any():count['diameters_with_state_only_or_mixed_effect']+=1
        # Independently enumerate which channels failed in each run, no use of formula here.
        failures=[frozenset(c) for i in range(t+1) for c in itertools.combinations(range(q+r),i)]
        masks={}
        for B,C in itertools.product(failures,repeat=2):
            failed=B|C;intact=tuple(i for i in range(q) if i not in failed)
            keep=[i for i in range(r) if i+q not in failed]
            possible=~disj[:,:,keep].any(2)
            if intact not in masks:masks[intact]=np.zeros((n,n),dtype=bool)
            masks[intact]|=possible
        count['pairs_of_patterns']+=len(failures)**2
        numeric=np.full((n,n),-np.inf)
        for intact,eligible in masks.items():
            if not np.any(eligible):continue
            # Bound variable_i - variable_j by M_ij. The two origins coincide.
            B=np.full((2*m,2*m),np.inf);B[:m,:m]=D;B[m:,m:]=D
            B[m-1,-1]=B[-1,m-1]=0
            for i in intact:
                a=A[i];B[a,a+m]=B[a+m,a]=min(B[a,a+m],2*eta[i])
            if it%5==0:
                u,v=np.where(np.isfinite(B));e=np.eye(2*m)
                i,j=np.argwhere(eligible)[it%eligible.sum()]
                lp=linprog(e[m+j]-e[i],A_ub=e[u]-e[v],b_ub=B[u,v],A_eq=e[[m-1]],b_eq=[0],bounds=(None,None),method='highs')
                assert lp.success
            for l in range(2*m):B=np.minimum(B,B[:,[l]]+B[[l],:])
            if it%5==0:
                assert abs(B[i,m+j]+lp.fun)<1e-8
                count['linear_programs']+=1
            numeric=np.maximum(numeric,np.where(eligible,B[:n,m:m+n],-np.inf))
        assert np.array_equal(numeric,closed)
        # Draw legal responses, honest interval reports, and gross errors, verify decoder guarantee.
        for j in range(20):
            f=X[rng.integers(len(X))];ix=rng.integers(n)
            Z=f[A]+rng.integers(-eta,eta+1);L=V[ix]+rng.integers(-W[ix],W[ix]+1)
            B=failures[rng.integers(len(failures))]
            for i in B:
                if i<q:Z[i]=rng.integers(-100,101)
                else:L[i-q]=rng.integers(-10,11)
            d=(abs(V-L)>W).sum(1)
            U=[];Low=[]
            for x in np.flatnonzero(d<=t):
                b=t-d[x]
                U.append(min(D[x,-1],sorted(list(Z+eta+D[x,A])+[np.inf]*(t+1))[b]))
                Low.append(max(-D[-1,x],sorted(list(Z-eta-D[A,x])+[-np.inf]*(t+1),reverse=True)[b]))
            assert min(Low)<=f[ix]<=max(U) and max(U)-min(Low)<=closed.max()
            count['transcripts']+=1
        count['instances']+=1;count['comparisons']+=n*n
        count['negative_bounds']+=int((D<0).any())
    return count
if __name__=='__main__':
    count=check()
    print(count)
    (p/'resultados'/'contraste.json').write_text(json.dumps(count,indent=2))

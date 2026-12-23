"""Adaptive lower bound for the discrete allocation. No test labels used."""
import numpy as np,sys,json
from scipy.optimize import linprog
from threadpoolctl import threadpool_limits
def cuts(Z,H,N,cap,choice,rounds=40,witness=False):
 G,M,T=Z.shape
 z=Z.transpose(2,0,1)
 base=np.min(z,-1).sum(-1)
 order=np.argsort(z,-1,kind='stable')
 inv=np.argsort(order,-1)
 inc=np.diff(np.take_along_axis(z,order,-1),axis=2).reshape(T,-1)
 def plane(X):
    # probability each jump is active at a given block and row
    w=X[np.arange(G)[None,:,None],order]
    weight=np.cumsum(w[:,:,::-1],2)[:,:,::-1][:,:,1:].reshape(T,-1)
    seq=np.argsort(-weight,axis=1,kind='stable')
    delta=np.take_along_axis(inc,seq,axis=1)
    val=np.log1p(delta/(base[:,None]+np.cumsum(delta,1)-delta))
    jump=np.empty_like(val);np.put_along_axis(jump,seq,val,axis=1)
    a=np.zeros_like(z);a[:,:,1:]=np.cumsum(jump.reshape(T,G,M-1),2)
    return (np.take_along_axis(a,inv,-1).mean(0)-H.mean(2))
 def truth(js):
    return float((np.log(Z[np.arange(G),js].sum(0))-H[np.arange(G),js].sum(0)).mean())
 X=np.eye(M)[choice];P=[];const=np.log(base).mean();lb=0.;save=None
 U=np.c_[np.kron(np.eye(G),np.ones((1,M))),np.zeros(G)]
 seq=[];centers=[]
 for k in range(rounds):
    if witness: centers.append(X.copy())
    a=plane(X)
    if not k:assert abs((a*X).sum()+const-truth(choice))<1e-10
    P.append(a.ravel())
    A=np.vstack([np.r_[N.ravel()/cap,0],np.c_[P,-np.ones(len(P))]])
    res=linprog(np.r_[np.zeros(G*M),1.],A_ub=A,b_ub=np.r_[1.,np.zeros(len(P))],A_eq=U,b_eq=np.ones(G),bounds=[(0,None)]*(G*M)+[(None,None)],method='highs')
    assert res.success
    X=res.x[:-1].reshape(G,M)
    # Explicit feasible dual by normalization, independent of solver tolerances
    dual=np.maximum(-res.ineqlin.marginals,0.)
    mix=dual[1:]/dual[1:].sum()
    c=(mix@np.array(P)).reshape(G,M)
    low=const-dual[0]+np.min(c+dual[0]*N/cap,axis=1).sum()
    if low>lb:
        lb=low;save=dict(mix=mix.tolist(),price=dual[0],coefficients=c.tolist())
        if witness: save["centers"]=centers.copy()
    seq.append(lb)
    if k>2 and (plane(X)*X).sum()-res.fun<1e-8:break
 assert lb<=truth(choice)+1e-8
 return dict(lower=lb,upper=truth(choice),gap=truth(choice)-lb,iterations=len(seq),history=seq,dual=save)
if __name__=='__main__':
 with threadpool_limits(1):
    for g in sys.argv[1:]:
        data=np.load('menus/'+g+'.npz');name='c'+g.replace('.','')
        r=json.load(open(name+'_bound.json'))
        out=cuts(**data,cap=r['cap'],choice=r['choices'])
        print(g,{k:out[k] for k in ('lower','upper','gap','iterations')},flush=True)
        json.dump(out,open(name+'_hull.json','w'))

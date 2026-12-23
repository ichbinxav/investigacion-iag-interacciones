from bank import *
from scipy.special import logsumexp
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import kron,eye
from time import perf_counter
def menu(Y,label):
    den=np.full(len(X),-np.inf)
    for i,w in grid(W):den=np.logaddexp(den,logsumexp((X@w.T).astype(float),1))
    Z=[];H=[];N=[]
    for i,w in grid(W):
        z=[];h=[];n=[]
        a=(X@w.T).astype(float);p=np.exp(a-den[:,None])
        for j,r in enumerate(RATES):
            b=Path(f'bank/{i}-{j}').read_bytes()
            V=unpack(w.shape,b)
            L=(Y@V.T).astype(float)
            z.append(np.exp(L-den[:,None]).sum(1));h.append((p*(L-a)).sum(1));n.append(len(b))
        Z.append(z);H.append(h);N.append(n)
    np.savez('menus/'+label+'.npz',Z=Z,H=H,N=N)
    return np.array(Z),np.array(H),np.array(N)
def optimize(Z,H,N,cap):
    # relaxed dual is a valid lower bound, even if integer solver stops early
    G,M=N.shape;idx=np.arange(G)
    def solve(cost):
        lo,hi=0.,1.
        for _ in range(65):
            lam=(lo+hi)/2
            j=np.argmin(cost+lam*N,1)
            if N[idx,j].sum()>cap:lo=lam
            else:hi=lam
        lb=np.min(cost+hi*N,1).sum()-hi*cap
        c=1e6*(cost-cost.min(1,keepdims=True))
        one=kron(eye(G),np.ones((1,M)))
        res=milp(c.ravel(),integrality=1,bounds=Bounds(0,1),
          constraints=[LinearConstraint(one,1,1),LinearConstraint(N.ravel(),ub=cap)],
          options={'time_limit':4,'mip_rel_gap':1e-8})
        if res.x is None:js=np.argmin(cost+hi*N,1)
        else:js=res.x.reshape(G,M).argmax(1)
        assert N[idx,js].sum()<=cap
        return js,float(lb)
    lower=Z.min(1).sum(0);upper=Z.max(1).sum(0)
    slope=np.divide(np.log1p((upper-lower)/lower),upper-lower,out=1/lower,where=upper>lower)
    values=[];old=None
    for it in range(6):
        cost=(slope*Z-H).mean(2);js,lb=solve(cost)
        if it==0:
            floor=lb+np.mean(np.log(lower)-slope*lower)
            band=np.mean(-np.log(slope)-1-np.log(lower)+slope*lower)
        total=Z[idx,js].sum(0)
        kl=float(np.mean(np.log(total)-H[idx,js].sum(0)))
        if old is not None and kl>=values[-1]-1e-11:break
        old=js.copy();values.append(kl);slope=1/total
    js=old
    # submodular lower envelope, increments of the chosen codes first
    alt=np.zeros_like(Z)
    for t in range(Z.shape[-1]):
        z=Z[:,:,t];order=np.argsort(z,1);inc=np.diff(np.sort(z,1),axis=1)
        active=np.argsort(order,1)[idx,js,None]>np.arange(M-1)
        seq=np.argsort(~active.ravel(),kind='stable')
        mass=inc.ravel()[seq]
        gain=np.log1p(mass/(lower[t]+np.cumsum(mass)-mass))
        increments=np.empty_like(inc);increments.flat[seq]=gain
        alt[idx[:,None],order[:,1:],t]=np.cumsum(increments,axis=1)
    _,lb=solve((alt-H).mean(2))
    subfloor=lb+np.log(lower).mean()
    bound=max(0.,floor,subfloor)
    assert bound<=values[-1]+1e-7
    return js,dict(kl_path=values,secant_lower=floor,band=band,sub_lower=subfloor,gap=values[-1]-bound,cap=int(cap),used=int(N[idx,js].sum()),choices=js.tolist())
def write(tag,g,js):
    wr=init(tag);applyin(wr,inputmenu(float(g)))
    for (i,w),j in zip(grid(W),js):
        wr.add('embed_out.weight',i,w.shape,Path(f'bank/{i}-{j}').read_bytes())
    wr.finish()
    assert wr.n==src.total and 8*path(tag).stat().st_size<=2.5*wr.n
def main(g):
    tag='c'+g.replace('.','')
    target=Path('menus/'+g+'.npz')
    if not target.exists():menu(np.load('Y'+g+'.npy'),g)
    arr=np.load(target)
    cap=int(src.total*2.5/8)-path('in'+g).stat().st_size-3500
    js,log=optimize(arr['Z'],arr['H'],arr['N'],cap)
    print(tag,log,flush=True)
    write(tag,g,js)
    json.dump(log,open(tag+'_bound.json','w'))
    evaluate(70,tag,'dev')
if __name__=='__main__':
 for g in sys.argv[1:]:main(g)

from init import *
sys.path.insert(0,str(base.parent/'interacciones_cero_vii'))
from ranking import solve,minimum
D=W.astype('d')
t=time.perf_counter()
u=D.mean(0); u/=np.linalg.norm(u)
a=D@u;A=D-a[:,None]*u
cuts=[448,488,506,510]
r=[np.linalg.norm(A[:,n:],axis=1) for n in cuts]
P=A[:,:448].astype("f")
Q=A[:,510:].astype("f2")
err=np.linalg.norm(A[:,510:]-Q.astype("d"),axis=1)
norms=np.linalg.norm(D,axis=1)
keys=np.argsort(-norms);sorted_norms=norms[keys];packed=P[keys];del P
setup=time.perf_counter()-t
H=W.astype('f2').astype('f')
e=np.linalg.norm(D-H,axis=1)
res={'setup':setup}
def test(x):
    v=x-u*(u@x)
    ux=u@x;nv=np.linalg.norm(v[448:])
    seed=keys[:64]
    lo=a[seed]*ux+packed[:64]@v[:448].astype("f")-r[0][seed]*nv-.002
    stop=np.searchsorted(-sorted_norms,-(np.partition(lo,-3)[-3]-1e-8)/np.linalg.norm(x),side="right")
    stop=max(64,stop);idx=keys[:stop]
    y=np.zeros(len(a));gap=norms*np.linalg.norm(x)+1e-8
    y[idx]=a[idx]*ux+packed[:stop]@v[:448].astype("f")
    gap[idx]=r[0][idx]*nv+.002
    sizes=[stop]
    for j,n in enumerate(cuts):
        if j:
            p=cuts[j-1]
            y[idx]+=A[idx,p:n]@v[p:n]
            gap[idx]=r[j][idx]*np.linalg.norm(v[n:])+.002
        floor=np.partition(y[idx]-gap[idx],-3)[-3]
        idx=idx[y[idx]+gap[idx]>=floor];sizes.append(len(idx))
    idx=np.sort(idx)
    y[idx]=a[idx]*(u@x)+A[idx,:510]@v[:510]
    y[idx]+=Q[idx].astype("d")@v[510:]
    gap[idx]=err[idx]*np.linalg.norm(v[510:])+1e-8
    ids,c,ext=solve(y[idx]-gap[idx],y[idx]+gap[idx],lambda i:D[idx[i]]@x,3)
    return idx[ids],c,sizes,y,gap
for f in ['fresh','audit']:
    hist=np.zeros(4,int);sizes=np.zeros(len(cuts)+1,int)
    steps=opened=old=oracle=removed=left=0;direct=partial=0.
    for seq in np.load(iv/(f+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(8):
            v=x.astype('d')
            t=time.perf_counter();ids,c,s,y,gap=test(v);partial+=time.perf_counter()-t
            t=time.perf_counter();truth=D@v
            expected=np.argsort(-truth,kind='stable')[:3];direct+=time.perf_counter()-t
            assert np.all(abs(y-truth)<=gap) and np.array_equal(ids,expected)
            z=H@x;d=e*np.linalg.norm(v)+.002
            w,h,ext=solve(z-d,z+d,lambda i:D[i]@v,3)
            assert np.array_equal(w,expected)
            mask=z+d>=truth[w[-1]];mask[w]=False
            b=int(mask.sum()+minimum(z-d,z+d,truth,w,ext))
            assert 0<=h-b<=3
            if h>b:
                removed+=int(c==0);left+=c
            steps+=1;opened+=c;sizes+=s;old+=h;oracle+=b
            x=red.step(ids[0],16+j)
    res[f]=dict(steps=steps,old=old,oracleVII=oracle,old_excess_cases_zero_full=removed,full_in_excess_cases=left,full=opened,sizes=sizes.tolist(),partial=partial,direct=direct)
    print(res,flush=True);(base/'indice.json').write_text(json.dumps(res,indent=2))

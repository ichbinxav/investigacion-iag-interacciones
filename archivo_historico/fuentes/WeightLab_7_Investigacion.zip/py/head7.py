"""Finite equal-byte menu of row amplitudes and reserved direction coefficients.
Certificate via aggregate mass and the log-sum inequality. No labels."""
from joint7 import *
def head(tag,body):
 C=np.load('cal.npy')
 m=Patched(70,tag)
 if body!='base':m.apply('70_'+tag+'_'+body)
 src=Model(70,'fp');X=src.hidden(C);Y=m.hidden(C)
 key='embed_out.weight';order=np.argsort(m.mapping)
 W=np.vstack([w for i,w in src.stream(key)])[order];W-=W.mean(0)
 den=np.full(len(X),-np.inf)
 for i in range(0,len(W),1024):den=np.logaddexp(den,logsumexp((X@W[i:i+1024].T).astype('d'),axis=1))
 Z=[];H=[];patches=[]
 names=['identity','norm','ls','centered','rescale','both','lower','upper']
 for j,(i,sh,o,n) in enumerate(m.idx[key]):
    m.file.seek(o);b=m.file.read(n)
    assert b[0:1]==b'P';raw,tail=unframe(b[1:]);coeff,bodydata=unframe(tail)
    u=np.frombuffer(raw,'<f4').reshape(-1,sh[1]);assert len(u)==1
    old=np.frombuffer(coeff,'<f4').astype('d')
    t=rowpos(sh,b)
    # e8 row gains or fixed scale when entropy-coded binary rows were used
    a=np.frombuffer(b,dtype='<f2',count=sh[0],offset=t).astype('d') if t is not None else np.ones(sh[0])
    V=unpack(sh,b);v=V-(V@u.T)@u
    w=W[i:i+len(V)];w0=w-(w@u.T)@u
    z=X@w.T;p=np.exp(z-den[:,None])
    dot=np.sum(v*v,axis=1).clip(1.e-10)
    norm=np.sqrt((w0*w0).sum(1)/dot)
    ls=(v*w0).sum(1)/dot
    L=Y@v.T;h=Y@u.T;const=h/h.mean()
    # penalized least squares for two regressors, centered by soft-mass-free projection onto h
    G=L-const*((L*const).sum(0)/(const*const).sum())
    R=z-Y@V.T
    reg=(G*G).sum(0)
    delta=(G*R).sum(0)/(1.5*reg+1.e-8)
    beta=lambda d:((R-d*L)*h).sum(0)/(h*h).sum()
    delta=delta.clip(-.18,.18) if t else np.zeros_like(delta)
    props=[(0,0),(norm-1,0),(ls-1,0),(0,beta(0)),(delta,0),(delta,beta(delta)),(-.04,0),(.04,0)]
    zi=[];hi=[];pi=[]
    for ii,(dg,db) in enumerate(props):
        cc=(old+db).astype('<f4').tobytes()
        start=1+4+len(raw)+4
        stop=t+2*len(a) if t else start+len(cc)
        payload=cc
        if t:
            payload+=b[start+len(cc):t]+(a*np.clip(1+dg,.6,1.4)).astype('<f2').tobytes()
        data=b[:start]+payload+b[stop:];assert len(b)==len(data)
        if ii==0:assert data==b
        y=(Y@unpack(sh,data).T).astype('d')
        zi.append(np.exp(y-den[:,None]).sum(1));hi.append((p*(y-z)).sum(1));pi.append((start,payload))
    patches.append(pi);Z.append(zi);H.append(hi)
    if j%10==0:print(tag,j,flush=True)
 Z=np.array(Z);H=np.array(H)
 chosen,info=opt(Z,H)
 info['options']=names
 for label,choice in [('menu',chosen),('ls',np.full(len(chosen),2)),('norm',np.full(len(chosen),1))]:
    for j,(_,_,o,_) in enumerate(m.idx[key]):m.patch[o]=patches[j][choice[j]]
    name='70_'+tag+'_'+body+label;m.save(name);info[label+'_sha256']=digest(m)
 np.savez('mass_'+tag+'_'+body+'.npz',Z=Z,H=H)
 json.dump(info,open('head_'+tag+'_'+body+'.json','w'))
 print(tag,body,info,flush=True)
def opt(Z,H):
 g,k,t=Z.shape;ids=np.arange(g)
 def f(a):return float((np.log(Z[ids,a].sum(0))-H[ids,a].sum(0)).mean())
 starts=[f(np.full(g,s)) for s in range(k)]
 a=np.full(g,np.argmin(starts))
 steps=[f(a)]
 for it in range(24):
    b=a.copy()
    for j in range(g):
        total=Z[ids,a].sum(0)-Z[j,a[j]]
        v=(np.log(total+Z[j])-H[j]).mean(1)
        if v.min()+1e-14<v[a[j]]:a[j]=np.argmin(v)
    steps.append(f(a))
    if (b==a).all():break
 A=Z[ids,a];P=A/A.sum(0)
 # Exact in real arithmetic. This is a floating point evaluation of the lower bound.
 loss=(P[:,None,:]*np.log(Z/A[:,None,:])-H+H[ids,a][:,None,:]).mean(2)
 L=max(0.,f(a)+loss.min(1).sum())
 return a,dict(choices=a.tolist(),uniform=starts,history=steps,upper=f(a),lower=L,gap=f(a)-L)
if __name__=='__main__':head(*sys.argv[1:])

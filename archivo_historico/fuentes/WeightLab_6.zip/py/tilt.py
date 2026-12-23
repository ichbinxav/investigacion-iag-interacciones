from bank import *
from scipy.special import logsumexp
def refine(g):
 tag='c'+g.replace('.','')
 m=Model(70,tag);Y=np.load('Y'+g+'.npy');D=Y@u.T
 h=D.mean();s=D/h
 print('s',s.min(),s.mean(),s.max(),flush=True)
 a0=np.full(len(X),-np.inf);a1=a0.copy()
 V=np.vstack([w for i,w in m.stream('embed_out.weight')])
 def norm(xx,T):
    den=a0.copy()
    for i,w in grid(T):den=np.logaddexp(den,logsumexp(xx@w.T,1))
    return den[:,None]
 a0x=norm(X,W);a1x=norm(Y,V)
 results=[];delta=[];red=0
 for i,w in grid(W):
    L=X@w.T-a0x;M=Y@V[i:i+len(w)].T-a1x
    p=np.exp(L);q=np.exp(M)
    r=(p*s).sum(0)
    x=np.zeros(len(w))
    # damp changes with equivalent mass of 0.002, bound any shift to one nat
    lam=.002+.12*q.sum(0)
    for _ in range(5):
        e=np.exp(s*x).astype('f')*q*s
        x=np.clip(x-(e.sum(0)-r+lam*x)/((e*s).sum(0)+lam),-1,1)
    red+=np.sum(q*np.expm1(s*x)-p*(s*x))/len(Y)
    delta.extend(x)
 print('tangent delta',red,flush=True)
 a=np.array(delta)
 wr=Writer(70,'r'+tag[1:]);wr.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 for k,arr in m.idx.items():
    for i,sh,off,n in arr:
        m.file.seek(off);b=m.file.read(n)
        if k=='embed_out.weight':
            _,tail=unframe(b[1:]);old,tail=unframe(tail)
            b=prefix((np.frombuffer(old,'<f4')+a[i:i+sh[0]]/h)[:,None])+tail
            assert len(b)==n
        wr.add(k,i,sh,b)
 wr.finish()
 name='r'+tag[1:]
 assert path(name).stat().st_size==path(tag).stat().st_size
 V2=np.vstack([w for _,w in Model(70,name).stream('embed_out.weight')])
 a2=norm(Y,V2)
 kl=0
 for i,w in grid(W):
    L=X@w.T-a0x
    kl+=np.sum(np.exp(L)*(L-(Y@V2[i:i+len(w)].T-a2)))/len(Y)
 print(name,'real_kl_cal',kl,flush=True)
 evaluate(70,name,'dev')
if __name__=='__main__':
 for g in sys.argv[1:]:refine(g)

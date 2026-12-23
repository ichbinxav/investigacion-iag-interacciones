from model import *
def test(tag):
 m=Model(70,tag);a=np.load('ext.npy')
 x=np.concatenate([m.hidden(b).reshape(len(b),32,-1)[:,-1].copy() for b in np.array_split(a,12)])
 y=a[:,-1]
 if hasattr(m,'mapping'):y=m.mapping[y]
 den=np.full(len(y),-np.inf);mx=den.copy();truth=np.zeros(len(y));pred=np.zeros_like(y)
 for i,w in m.stream('embed_out.weight'):
    z=x@w.T;den=np.logaddexp(den,logsumexp(z,axis=1));t=(y>=i)&(y<i+len(w))
    truth[t]=z[t,y[t]-i]
    pred=np.where(z.max(1)>mx,z.argmax(1)+i,pred);mx=np.maximum(mx,z.max(1))
 np.save(tag+'_ext.npy',np.stack([den-truth,pred==y],axis=1))
 print(tag,np.exp(np.mean(den-truth)),(pred==y).sum(),flush=True)
test(sys.argv[1])

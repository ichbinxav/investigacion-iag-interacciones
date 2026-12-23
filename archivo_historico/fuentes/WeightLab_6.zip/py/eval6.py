from model import *
import resource
def run(tag):
 t=time.perf_counter()
 m=Model(70,tag)
 ids=np.load('hold.npy');ext=np.load('ext6.npy')
 x=np.concatenate([m.hidden(b) for b in np.array_split(ids,3)])
 u=np.concatenate([m.hidden(b).reshape(len(b),32,-1)[:,-1].copy() for b in np.array_split(ext,4)])
 X=np.vstack([x,u]);y=np.r_[ids[:,1:].ravel(),ext[:,-1]]
 freq=np.load('freq.npy')[y]
 if hasattr(m,'mapping'):y=m.mapping[y]
 den=np.full(len(y),-np.inf);mx=den.copy();truth=np.zeros(len(y));pred=np.zeros_like(y)
 for i,w in m.stream('embed_out.weight'):
    for j in range(0,len(y),2048):
        s=slice(j,j+2048);labels=y[s]
        z=X[s]@w.T;den[s]=np.logaddexp(den[s],logsumexp(z,axis=1));k=np.where((labels>=i)&(labels<i+len(w)))[0]
        truth[k+j]=z[k,labels[k]-i];pred[s]=np.where(z.max(1)>mx[s],z.argmax(1)+i,pred[s]);mx[s]=np.maximum(mx[s],z.max(1))
 a=np.stack([den-truth,pred==y,freq,np.exp(mx-den)],axis=1)
 np.save(tag+'_hold.npy',a)
 print(tag,m.bytes,8*m.bytes/m.total, np.exp(a[:-512,0].mean()),np.exp(a[-512:,0].mean()),a[-512:,1].sum(),time.perf_counter()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
if __name__=='__main__':
 for tag in sys.argv[1:]:run(tag)

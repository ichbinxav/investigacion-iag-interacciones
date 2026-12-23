"""Transfiere las selecciones congeladas de Paths. No reelige ni recalibra los grupos."""
import qwen as q
from qwen import np,Path,z,N,G,D,V,mm,tc,bf,logsumexp,time,factor
def main():
 t=time.time()
 short=np.arange(264,408)
 ids=np.r_[short,q.testid()]
 def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
 seen=set().union(*(grams(r) for r in z['seq'][:11]))
 for row in z['seq'][11:17]:
    assert not grams(row).intersection(seen)
    seen.update(grams(row))
 x,y=q.hidden()
 u=q.hidden(True)[0]
 hidden=np.ascontiguousarray(np.vstack([x[short],u[ids],y[ids]]))
 tgt=z['seq'][:,1:].ravel()[np.r_[short,ids,ids]]
 L=5;p=len(tgt)
 assert hidden.shape==(1488,D)
 for j in range(19):
    dst=Path('temporal')/f'control{j}.npz'
    if dst.exists():continue
    count=min(V-8192*j,8192)
    W=np.memmap(q.src/f'H{j}',dtype='<u2',mode='r').reshape(-1,D)
    assert W.shape==(count,D)
    masks=np.unpackbits(np.load(f'temporal/res{j}.npz')['masks'][2:],axis=2,bitorder='little')[:,:,:G].astype(bool)
    den=np.full((L,2,p),-np.inf)
    correct=np.zeros((L,p));mx=np.full((L,p),-np.inf);pred=np.zeros((L,p),'i4');err=np.zeros((L,p))
    for off in range(0,count,1024):
       a=8192*j+off;w=bf(W[off:off+1024]);n=len(w)
       low=tc(w,3)[0].reshape(n,G,128);high=tc(w,4)[0]
       rows=(tgt>=a)&(tgt<a+n)
       ref=mm(hidden,w)
       for i in range(L):
          if i==0:v=ref
          elif i==1:v=mm(hidden,high)
          else:v=mm(hidden,np.where(masks[i-2,off:off+n,:,None],high.reshape(n,G,128),low).reshape(n,D))
          for b,scale in enumerate(factor):
             den[i,b]=np.logaddexp(den[i,b],logsumexp(v*scale,axis=1))
          correct[i,rows]=v[rows,tgt[rows]-a]
          m=v.argmax(1);vl=v[np.arange(p),m]
          pred[i]=np.where(vl>mx[i],m+a,pred[i]);mx[i]=np.maximum(mx[i],vl)
          err[i]+=np.sum((v-ref)**2,axis=1,dtype='d')
    np.savez('temporal/controlparcial.npz',den=den,correct=correct,mx=mx,pred=pred,err=err)
    Path('temporal/controlparcial.npz').replace(dst)
    print(j,round(time.time()-t,1),flush=True)
if __name__=='__main__':main()

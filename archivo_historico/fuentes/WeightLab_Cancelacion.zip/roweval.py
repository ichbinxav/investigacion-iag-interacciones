from rowfit import *
def evaluate(mode,splits):
 m=Row(mode) if mode.startswith('row') else Model(70,mode)
 tag='v4c' if mode.startswith('row') else mode
 X=[];Y=[];N=[]
 for name in splits:
  x=np.load(tag+name+'.npy');ids=np.load(name+'.npy')
  X.append(x);Y.append(ids[:,-1] if name=='ext' else ids[:,1:].ravel());N.append(len(ids))
 x=np.vstack(X);y=np.concatenate(Y)
 if hasattr(m,'mapping'):y=m.mapping[y]
 den=np.full(len(y),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
 for i,w in m.stream(K):
  for j in range(0,len(y),512):
   sl=slice(j,j+512);a=x[sl]@w.T;z=y[sl];ix=np.where((z>=i)&(z<i+len(w)))[0]
   truth[j+ix]=a[ix,z[ix]-i];den[sl]=np.logaddexp(den[sl],logsumexp(a,1));hi=a.max(1);pred[sl]=np.where(hi>mx[sl],i+a.argmax(1),pred[sl]);mx[sl]=np.maximum(mx[sl],hi)
 start=0
 for n,name,v in zip(N,splits,Y):
  sl=slice(start,start+len(v));d=(den[sl]-truth[sl]).reshape(n,-1).mean(1)
  print(mode,name,np.exp(d.mean()),(pred[sl]==y[sl]).mean(),flush=True)
  np.save('res_'+mode+'_'+name,d);start+=len(v)
 return d.mean()
if __name__=='__main__':
 best=min(['rowbias','rowjoint','rowhead'],key=lambda mode:evaluate(mode,['dev']))
 print('selected',best,flush=True)
 evaluate(best,['test','extra','new','ext'])
 for mode in ['safe','g4']:evaluate(mode,['new','ext'])

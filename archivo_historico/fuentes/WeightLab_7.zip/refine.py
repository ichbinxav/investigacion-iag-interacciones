from frozen import *
m=Frozen();s=Model(70,'safe')
params=np.fromfile('groups.fix','<f2').astype('f').reshape(-1,2).repeat(128,0)
ids=np.load('cal.npy')
X=m.hidden(ids);Y=s.hidden(ids)
# parallel vocabulary in original teacher order
def base(i,w,x):
 a,b=params[i:i+len(w)].T
 return (x@w.T)*(1+a)+b
def packed(x):return np.clip(np.round(x),-127,127).astype('i1')
def train():
 den=np.full(len(X),-np.inf);tden=den.copy()
 for i,w in m.stream(K):den=np.logaddexp(den,logsumexp(base(i,w,X),1))
 # reordered teacher, memory resident
 R=np.vstack([w for i,w in s.stream(K)])[np.argsort(m.mapping)]
 for i in range(0,len(R),1024):tden=np.logaddexp(tden,logsumexp(Y@R[i:i+1024].T,1))
 print('den',den.mean(),flush=True)
 sets={};stats={}
 for i,w in m.stream(K):
  a=(base(i,w,X)-den[:,None]).astype('f');q=np.exp(a)
  b=(Y@R[i:i+len(w)].T-tden[:,None]).astype('f');p=np.exp(b)
  # refit potential log ratio against log probability, between unweighted and weighted
  for k,wt in [('mse',1),('root',.02+np.sqrt(q)*10),('kl',.00002+q)]:
   t=wt+np.zeros_like(a);t/=t.sum(0)
   mu=(t*a).sum(0);e=b-a;em=(t*e).sum(0)
   r=a-mu;v=(r*r*t).sum(0)
   u=(r*t*e).sum(0)/(v+.4)
   u=u.clip(-.3,.3);h=em-u*(mu+9)
   # include shrinkage in the quantized offset
   U=packed(u*384);H=packed(h*64)
   # cap tail for real size
   z=np.stack([U,H],1);z[max(0,48000-i):]=0
   sets.setdefault(k,[]).append(z)
   d=(a+9)*(z[:,0].astype('f')/384)+z[:,1].astype('f')/64
   stats[k]=stats.get(k,0)+np.sum(q*np.expm1(d)-p*d)/len(X)
 for k,L in sets.items():
  np.vstack(L)[:48000].tofile(k+'.fix');print(k,stats[k],flush=True)
if __name__=='__main__':train()

import numpy as np,itertools
def replay(y,p,w,K):
 e=K;ans=p.copy();reads=0
 for i in np.argsort(w,kind='stable'):
  if w[i]>e:break
  reads+=1;ans[i]=y[i]
  if y[i]!=p[i]:e-=w[i]
  if e<0:return len(y),y.copy()
 D=y!=p;cost=w[D].sum()
 if cost<=K:
  assert reads==np.sum(D|(w<=K-cost)) and np.array_equal(ans,y)
 return reads,ans
def run(title,x,y,split):
 p=x>=0;w=(np.abs(x).astype(float)+1)**2;blocks=lambda a:[slice(i,min(i+24,a)) for i in range(0,a,24)]
 k=max(int(w[s][y[s]!=p[s]].sum()) for s in blocks(split))
 print(title,'train test pos K',split,len(y)-split,int(y[split:].sum()),k)
 for factor in [1,4,16]:
  K=k*factor;tot=np.zeros(6,dtype=int)
  for sl in blocks(len(y)-split):
   s=slice(split+sl.start,split+sl.stop)
   n,out=replay(y[s],p[s],w[s],K)
   tot+=[n,int((w[s]<=K).sum()),int((y[s]&~out).sum()),int((~y[s]&out).sum()),int(w[s][y[s]!=p[s]].sum()>K),1]
  print(factor,tot.tolist())
a=np.load('suelo.npy').astype(int)
for t in [0,2000,2500]:
 run('soil'+str(t),((a[:,2]+a[:,3])//2-t)*(1 if t else -1),a[:,1]>=t if t else a[:,1]<=0,int(sum(a[:,0]<=2020)))
z=np.load('estaciones.npz')
a=np.vstack([z['meteo'],z['saale']]).astype('i8')
for t in [2200,2400,2500]:
 run('weather'+str(t),a[:,0]*a[:,1]-10000*t,a[:,3]>=t,len(z['meteo']))

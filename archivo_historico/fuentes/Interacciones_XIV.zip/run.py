import numpy as np
def compare(name,train,y,xtrain,x,T):
 K=int(abs(np.diff(train)).max());R=int(abs(train-xtrain).max())
 print(name,len(train),len(y),'K,R vs actual',K,R,abs(np.diff(y)).max(),abs(y-x).max())
 for t in T:
  for f in (1,2):
   k=K*f;r=R*f
   for mode in ('sensor','time','both'):
    l=-10**9;u=-l;reads=alarm=0;ans=np.empty(len(y),bool)
    for i,xi in enumerate(x.tolist()):
     if mode!='sensor':l-=k;u+=k
     else:l=-10**9;u=-l
     if mode!='time':l=max(l,xi-r);u=min(u,xi+r)
     if l>u or l<t<=u:
      v=int(y[i]);reads+=1
      if not l<=v<=u:alarm+=1
      l=u=v
     ans[i]=l>=t
    truth=y>=t
    print(name,t,f,mode,int(truth.sum()),reads,int((truth&~ans).sum()),int((ans&~truth).sum()),alarm,flush=True)
a=np.load('suelo.npy').astype('i8');j=sum(a[:,0]<=2020);y=a[:,1]*2;x=a[:,2]+a[:,3]
compare('soil',y[:j],y[j:],x[:j],x[j:],[5000,4000,1])
z=np.load('estaciones.npz');a=np.vstack([z['meteo'],z['saale']]).astype('i8');j=len(z['meteo']);y=a[:,3]*10000;x=a[:,0]*a[:,1]
compare('air',y[:j],y[j:],x[:j],x[j:],[22000000,24000000,25000000])

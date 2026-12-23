import numpy as np
for file in ('nuevo','suelo'):
 a=np.load(file+'.npy').astype('i8');j=sum(a[:,0]<=2020);y=a[:,1]*2;x=a[:,2]+a[:,3]
 k=max(abs(np.diff(y[:j])));r=max(abs(y[:j]-x[:j]));x=x[j:];y=y[j:]
 print(file,j,len(y),k,r,max(abs(np.diff(y))),max(abs(y-x)),flush=True)
 for f in (1,2):
  for t in (4000,4400,5000):
   L,U=-10**8,10**8;reads=0;bad=False;ans=[]
   for i,z in enumerate(x.tolist()):
    L=max(L-int(f*k),z-int(f*r));U=min(U+int(f*k),z+int(f*r))
    if bad or L>U or L<t<=U:
     v=int(y[i]);reads+=1
     if not L<=v<=U:bad=True
     L=U=v
    ans.append(L>=t)
   p=np.array(ans);b=y>=t
   print(f,t,int(b.sum()),reads,bad,int((b&~p).sum()),int((p&~b).sum()),int(((x-f*r<t)&(x+f*r>=t)).sum()),flush=True)

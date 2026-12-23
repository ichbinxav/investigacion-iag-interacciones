from sense import *
def propose(A,y):
 y=np.clip(y,-1801,1801)
 B=2*A-1;x=np.zeros(256);j=[]
 for _ in range(24):
    v=y-A@x;v-=np.median(v);d=max(4,3*np.median(abs(v)));v=np.clip(v,-d,d)
    c=abs(B.T@v);c[j]=-1;j.append(c.argmax())
    x=fit(A,y,j)
    if np.count_nonzero(abs(x)>40)<=15 and (abs(y-A@x)>2).sum()<=4:break
 ids=np.argsort(-abs(x))[:15];ids=ids[abs(x[ids])>40]
 z=np.zeros(256);z[ids]=np.where(x[ids]>0,1,-1)*np.clip(abs(x[ids]),80,120)
 return z
def trial(s,k,mode,m):
 r=np.random.default_rng(s+k*100);x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
 A=r.integers(2,size=(m,256)).astype(float);y=A@x+r.uniform(-1,1,m)
 i=r.choice(m-24,4,False)
 if mode==1:y[i]=2000
 if mode==2:y[i]+=r.uniform(-120,120,4)
 if mode==3:y[i]-=A[i,j[0]]*x[j[0]]
 if mode==4:y[-4:]=2000
 t=time.perf_counter();z=propose(A[:-24],y[:-24]);ok=max(abs(y[-24:]-A[-24:]@z))<=32
 match=set(np.flatnonzero(z))==set(j)
 return [s,k,mode,m,int(ok),int(match),int(ok and not match),1000*(time.perf_counter()-t)]
if __name__=='__main__':
 with open('fast.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode m accept match wrong ms'.split())
    for s in range(110000,110050):
     for k in (1,8,15):
      for mode in range(5):
       for m in (80,91):w.writerow(trial(s,k,mode,m))

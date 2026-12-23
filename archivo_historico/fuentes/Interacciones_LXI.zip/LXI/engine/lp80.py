from fast import *
from rescue import raw
def hybrid(A,y):
 z=propose(A,y)
 def score(v):return np.partition(abs(A@v-y),-5)[-5]
 best=score(z)
 for w in [.3,.18]:
    if best<=2:break
    b=raw(A,y,w)
    if b is None:continue
    order=np.argsort(-abs(b))
    for k in range(15,0,-1):
        ids=order[:k]
        x=fit(A,y,ids);x[ids]=np.where(x[ids]>0,1,-1)*np.clip(abs(x[ids]),80,120)
        if score(x)<best:z=x;best=score(x)
 return z
def trial(s,k,mode,m):
 r=np.random.default_rng(s+k*100);x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
 A=r.integers(2,size=(m,256)).astype(float);y=A@x+r.uniform(-1,1,m)
 i=r.choice(m-24,4,False)
 if mode==1:y[i]=2000
 if mode==2:y[i]+=r.uniform(-120,120,4)
 if mode==3:y[i]-=A[i,j[0]]*x[j[0]]
 if mode==4:y[-4:]=2000
 t=time.perf_counter();z=hybrid(A[:-24],y[:-24]);ok=max(abs(y[-24:]-A[-24:]@z))<=32
 match=set(np.flatnonzero(z))==set(j)
 return [s,k,mode,m,int(ok),int(match),int(ok and not match),1000*(time.perf_counter()-t)]
if __name__=='__main__':
 with open('lp.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode m accept match wrong ms'.split())
    for s in range(112000,112015):
     for k in (1,8,15):
      for mode in range(5):
       for m in (80,):w.writerow(trial(s,k,mode,m))

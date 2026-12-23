from compat78 import *
from rescue import raw
def solve80(A,y):
 z=hybrid(A,y);v=compatible(A,y,z)
 if v is not None:return v
 for weight in (.25,.45,.14):
    b=raw(A,y,weight)
    if b is None:continue
    order=np.argsort(-abs(b))
    for k in (15,14,13,12,10,8,1):
        ids=order[:k].copy()
        for u in [-1]+list(order[k:k+15]):
            for h in ([k-1] if u==-1 else reversed(range(max(0,k-6),k))):
                group=ids.copy()
                if u!=-1:group[h]=u
                z=fit(A,y,group)
                if min(abs(z[group]))<60:continue
                if np.partition(abs(A@z-y),-5)[-5]>5:continue
                v=compatible(A,y,z)
                if v is not None:return v
 return None
def test(s,k,mode):
 r=np.random.default_rng(s+k*100);x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
 A=r.integers(2,size=(78,256)).astype(float);y=A@x+r.uniform(-1,1,78);i=r.choice(78,4,False)
 if mode==1:y[i]=2000
 if mode==2:y[i]+=r.uniform(-120,120,4)
 if mode==3:y[i]-=A[i,j[0]]*x[j[0]]
 if mode==4:y[i]*=-1
 t=time.perf_counter();v=solve80(A,y)
 return [s,k,mode,int(v is not None),int(v is not None and set(np.flatnonzero(v))!=set(j)),1000*(time.perf_counter()-t)]
if __name__=='__main__':
 with open('retry78.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode feasible wrong ms'.split())
    for s in range(116000,116030):
     for k in (1,8,15):
      for mode in range(5):w.writerow(test(s,k,mode))
     f.flush()

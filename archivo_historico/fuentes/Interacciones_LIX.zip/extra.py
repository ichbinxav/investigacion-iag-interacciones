from retry78 import *
def repair(A,y):
 keep=np.abs(y)<=1801
 if keep.sum()<len(y)-4:return None
 for weight in ([0] if sum(~keep)==4 else [.29,.17,.48]):
    b=raw(A[keep],y[keep],weight)
    if b is None:continue
    for _ in range(4):
        ids=np.argsort(-abs(b))
        for k in range(15,0,-1):
            js=ids[:k]
            z=fit(A[keep],y[keep],js)
            if np.partition(abs(A@z-y),-5)[-5]>5:continue
            v=compatible(A,y,z)
            if v is not None:return v
        clean=np.argsort(abs(A@b-y))[:-4]
        b=raw(A[clean],y[clean],0)
        if b is None:break
 return None
def test(s,k,mode):
 r=np.random.default_rng(s+k*100);x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
 A=r.integers(2,size=(78,256)).astype(float);y=A@x+r.uniform(-1,1,78);i=r.choice(78,4,False)
 if mode==1:y[i]=2000
 if mode==2:y[i]+=r.uniform(-120,120,4)
 if mode==3:y[i]-=A[i,j[0]]*x[j[0]]
 if mode==4:y[i]*=-1
 t=time.perf_counter();v=repair(A,y) if max(abs(y))>1801 else None
 if v is None:v=solve80(A,y)
 if v is None:v=repair(A,y)
 return [s,k,mode,int(v is not None),int(v is not None and set(np.flatnonzero(v))!=set(j)),1000*(time.perf_counter()-t)]
if __name__=='__main__':
 with open('extra.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode feasible wrong ms'.split())
    for s in range(116000,116030):
     for k in (1,8,15):
      for mode in range(5):w.writerow(test(s,k,mode))
     f.flush()

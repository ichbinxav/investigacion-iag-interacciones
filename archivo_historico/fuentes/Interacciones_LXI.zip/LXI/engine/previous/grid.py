from solve import *
from math import comb
def bound(m):
 t=[0]
 for h in range(1,31):
    a=comb(h,h//2); b=2**h-a
    t.append(sum(comb(m,j)*b**j*a**(m-j) for j in range(9))<<((30-h)*m))
 risks=[]
 for s in range(16):
    z=0
    for q in range(s+1):
     for w in range(16-q):
      if s-q+w:
       for r in range(q+1):
        z+=comb(s,q)*comb(256-s,w)*comb(q,r)*8**q*16**w*t[s-q+w+r]
    risks.append(z)
 return max(risks)/2**(30*m),risks.index(max(risks)),max(risks)*1000<2**(30*m)
def accept(A,y,x):
 j=np.flatnonzero(abs(x)>40)
 if len(j)>15:return None
 z=np.sign(x[j])*(82.5+5*np.clip(np.floor((abs(x[j])-80)/5),0,7))
 return set(j) if np.count_nonzero(abs(y-A[:,j]@z)>38.5)<=4 else None
def fit(A,y,j):
 D=A[:,j];idx=np.arange(len(y));x=np.zeros(256)
 for _ in range(5):
    x[j]=np.linalg.lstsq(D[idx],y[idx],rcond=None)[0];idx=np.argsort(abs(y-D@x[j]))[:107]
 return x
def fast(A,y,robust=True):
 B=2*A-1;u=np.clip(y,-1801,1801);v=u-u.mean()
 j=[];x=np.zeros(256)
 for _ in range(24):
    if robust:
        v=y-A@x;v-=np.median(v);v=np.clip(v,-max(4,3*np.median(abs(v))),max(4,3*np.median(abs(v))))
    c=abs(B.T@v);c[j]=-1;j.append(c.argmax())
    if robust:x=fit(A,y,j)
    else:
        x[j]=np.linalg.lstsq(A[:,j],y,rcond=None)[0];v=y-A@x
    a=accept(A,y,x)
    if a is not None:return a
 return None
if __name__=='__main__':
 for m in (110,111,112):print(m,bound(m))
 with open('grid.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode method abstain wrong ms'.split())
    for s in range(92000,92050):
     for k in (1,8,15):
      for mode in range(4):
       A,y,j=sample(s,k,mode)
       for name in ['greedy','trim','LP']:
        t=time.perf_counter()
        if name=='LP':
            a=decode(A,y,.25)
            if a is not None:a=accept(A,y,fit(A,y,list(a)))
        else:a=fast(A,y,name=='trim')
        w.writerow([s,k,mode,name,int(a is None),int(a is not None and a!=j),1000*(time.perf_counter()-t)])
     f.flush()

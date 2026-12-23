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
        z+=comb(s,q)*comb(256-s,w)*comb(q,r)*5**q*10**w*t[s-q+w+r]
    risks.append(z)
 return max(risks)/2**(30*m),risks.index(max(risks)),max(risks)*1000<2**(30*m)
def accept(A,y,x):
 j=np.flatnonzero(abs(x)>40)
 if len(j)>15:return None
 a=x[j];lo=np.where(a>0,82,-118)
 u=np.clip((a-lo)/9,0,4)
 z=lo+9*np.floor(u)
 D=A[:,j];res=y-D@z
 if (abs(res)>38.5).sum()<=4:return set(j)
 for i in np.argsort(-(u-np.floor(u))):
    if u[i]==np.floor(u[i]):break
    res-=9*D[:,i]
    if (abs(res)>38.5).sum()<=4:return set(j)
 return None
def fit(A,y,j):
 D=A[:,j];idx=np.arange(len(y));x=np.zeros(256)
 for _ in range(5):
    x[j]=np.linalg.lstsq(D[idx],y[idx],rcond=None)[0];idx=np.argsort(abs(y-D@x[j]))[:len(y)-4]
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

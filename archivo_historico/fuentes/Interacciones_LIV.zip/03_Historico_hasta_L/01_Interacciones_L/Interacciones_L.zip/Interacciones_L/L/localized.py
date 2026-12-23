import numpy as np,csv,time
from scipy.linalg import hadamard
# 3 mutually unbiased 16-dimensional Walsh bases
H=hadamard(16)
b=np.arange(16)[:,None]>>np.arange(4)&1
x,y,z,t=b.T
F=np.vstack([H,H*(-1)**(x*z+y*t),H*(-1)**(x*t+y*z+y*t)])
for i in range(3):
 for j in range(i):
    assert (abs(F[i*16:i*16+16]@F[j*16:j*16+16].T)==4).all()
assert np.array_equal(F.T@F,np.eye(16)*48)
A=np.vstack([(1+F)//2,np.ones((8,16),int)])
B=np.tile(A,(1,16))
def radius(f=4,eps=1):
 return 6*eps*np.sqrt((48-2*f)/(16*(2-f/3)))
def decide(raw,eps=1,f=4):
 return (abs(raw)>eps).sum(-1)>f
def fit(raw,eps=1,f=4):
    # Candidate fit by least trimmed squares. Check feasible raw residuals before reporting.
    total=np.median(raw[[0,*range(48,56)]])
    s=raw[:48]*2-total
    v=F.T@s/48
    for _ in range(12):
        ids=np.argsort(abs(F@v-s))[:48-f]
        v=np.linalg.lstsq(F[ids],s[ids],rcond=None)[0]
    ok=(abs(A@v-raw)>eps+1e-8).sum()<=f
    return v,ok
if __name__=='__main__':
 np.savetxt('local56.csv',B,fmt='%i',delimiter=',')
 rng=np.random.default_rng(50)
 h=np.zeros(256);h[0]=1;h[16]=-1
 assert not (B@h).any()
 with open('local.csv','w') as fout:
    w=csv.writer(fout);w.writerow(['k','size','fault','norm','detect','raw_in_bound','fit','err','cert_positions','false_positions'])
    for k in [0,1,3,7,15,16]:
     for scale in [1,4,16,40]:
      n=500
      u=np.zeros((n,16));idx=rng.random(u.shape).argsort(1)[:,:k]
      u[np.arange(n)[:,None],idx]=scale*rng.uniform(.5,1.5,(n,k))*rng.choice([-1,1],(n,k))
      base=rng.uniform(100,300,(n,256))
      def read(v):return np.round(2*(v+rng.uniform(-.25,.25,v.shape)))/2
      ref=base@B.T
      obs=read(ref+u@A.T)-read(ref)
      for fault in ['erase','spike']:
        r=obs.copy()
        ids=abs(r).argsort(1)[:,-4:]
        r[np.arange(n)[:,None],ids]=0 if fault=='erase' else 500
        hit=decide(r);norm=np.linalg.norm(u,axis=1);assert hit[norm>radius()].all() and (k or not hit.any())
        for i in range(n):
            ok=err=tp=fp=''
            if i<40:
                v,ok=fit(r[i]);err=np.linalg.norm(v-u[i])
                cert=(abs(v)>radius(eps=1+1e-8))&ok
                tp=sum(cert&(u[i]!=0));fp=sum(cert&(u[i]==0))
                assert not fp and (not ok or err<radius(eps=1+1e-8))
            w.writerow([k,scale,fault,norm[i],int(hit[i]),int(norm[i]>radius()),ok,err,tp,fp])
 print('radius',radius())

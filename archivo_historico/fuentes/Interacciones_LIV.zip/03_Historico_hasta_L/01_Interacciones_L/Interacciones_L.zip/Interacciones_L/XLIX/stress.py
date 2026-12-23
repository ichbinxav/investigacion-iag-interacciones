from core import *
import time,csv,resource
rng=np.random.default_rng(49)
D=catalog();plans={}
for name,(a,d,k,f) in D.items():plans[name]=a.astype(float)/d
for m in [32,64]:
 def add(key,a):plans[key+str(m)]=a.astype(float)
 add('Had',hadamard(256)[:m]*.5+.5)
 add('random',rng.integers(2,size=(m,256)))
 add('sparse',(rng.random((m,256))<.1))
 a=np.zeros((m,256))
 for j in range(256):a[rng.choice(m,9,False),j]=1
 add('regular',a)
 t=2*np.pi*np.arange(1,m//2+1)[:,None]*np.arange(256)/256
 add('Fourier',.5+.5*np.vstack([np.sin(t),np.cos(t)]))
 add('RS',cauchy(m if m<=25 else 23)/280 if m<=25 else np.array([[pow(i+j+1,-1,331)/330 for j in range(256)] for i in range(m)]))
 add('hybrid',np.vstack([plans['Q56' if m==64 else 'Q26'],rng.integers(2,size=(m-(56 if m==64 else 26),256))]))
 # balanced incidence blocks
 a=np.zeros((m,256))
 for i in range(m//16):a[i*16+np.arange(256)%16,rng.permutation(256)]=1
 add('partition',a)
plans['ETF120']=(masks()[1]+1)/2
np.savez_compressed('designs.npz',**plans)
individual=[];cases=[]
with open('stress.csv','w') as f:
 w=csv.writer(f);w.writerow(['name','m','k','f','amp','style','n','alarm','certificate','seconds'])
 for k,amp,faults,style in product([0,2,5,9,15,16],[1,8,16],[0,4],['grid','continuous']):
    n=640;i=np.arange(n)[:,None];x=np.zeros((n,256));idx=rng.random(x.shape).argsort(1)[:,:k]
    x[i,idx]=amp*rng.choice([-1,1],(n,k))*(1 if style=='grid' else rng.uniform(.5,1.5,(n,k)))
    base=rng.integers(100,300,(n,256)).astype(float)
    cases.append(x.copy())
    for name,A in plans.items():
        t=time.perf_counter();m=len(A)
        def take(b):return np.round(2*(b@A.T+rng.uniform(-.25,.25,(n,m))))/2
        y=np.abs(take(x+base)-take(base))
        # erase f largest absolute differences
        hit=(y>1).sum(1)>2*faults
        ok=False
        if name in D:
            _,d,K,F=D[name];ok=k>0 and k<=K and faults<=F and style=='grid' and amp>2*d
        individual.append(np.sort(y,axis=1)[:,-(2*faults+1)])
        assert (not ok or hit.all()) and (k or not hit.any())
        w.writerow([name,m,k,faults,amp,style,n,hit.sum(),n*int(ok),time.perf_counter()-t])
print(resource.getrusage(0).ru_maxrss)
np.savez_compressed('samples.npz',diff=np.stack(cases),critical=np.stack(individual))

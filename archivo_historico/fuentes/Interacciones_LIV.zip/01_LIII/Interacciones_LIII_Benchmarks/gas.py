import sys,csv,zipfile,numpy as np,time,resource
sys.path.insert(0,'../Interacciones_LIII_Core')
from control import alarm
z=zipfile.ZipFile(sys.argv[1])
def load(j):return np.array([[abs(float(x.split(b':')[1])) for x in l.split()[1:]] for l in z.open(f'Dataset/batch{j}.dat')])
a=load(1);print('cal',a.shape)
order=[np.arange(128),np.random.default_rng(53).permutation(128),np.argsort(-(a*a).mean(0))]
with open('gas.csv','w') as f:
 w=csv.writer(f);w.writerow(['batch','index','positive','natural','random','power'])
 for j in range(2,11):
    X=load(j);assert X.shape[1]==128
    for i,x in enumerate(X):
        obs=[alarm(128,lambda l,r:x[o[l]],1,10000.) for o in order]
        assert all(y==(x.max()>=10000) for y,t in obs)
        w.writerow([j,i,int(obs[0][0]),*[t for y,t in obs]])
T=np.loadtxt('gas.csv',skiprows=1,delimiter=',');print(len(T),T.sum(0),T.mean(0))
for n in (256,1024,65536,1048576):
 x=np.zeros(n);t=time.perf_counter();v,c=alarm(n,lambda l,r:x[l:r].max(),64)
 print(n,c,time.perf_counter()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

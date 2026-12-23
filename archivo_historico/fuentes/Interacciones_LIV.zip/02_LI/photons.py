import numpy as np,zipfile,io,re,time,resource,csv
from scipy.linalg import hadamard
from scipy.io import loadmat
from collections import defaultdict
t=time.perf_counter()
z=zipfile.ZipFile('photons.zip')
def scale(x):return (x-x.mean())/x.std(ddof=1)
gt=scale(loadmat(io.BytesIO(z.read(next(a for a in z.namelist() if a.endswith('ground_truth.mat')))))['ground_truth'])
H=hadamard(256).astype(float)
data=defaultdict(dict);duplicates=0
for n in sorted(z.namelist()):
 if not n.endswith('.csv'):continue
 a=np.loadtxt(io.BytesIO(z.read(n)),delimiter=',')
 if a.shape!=(512,4):print('incomplete',n,a.shape);continue
 i=int(re.search('Fluctuation_Set([0-9]+)',n)[1])
 bg,fl=a[1:3,3]
 if i in data[bg,fl]:duplicates+=1
 data[bg,fl][i]=a[::2,1:3]-a[1::2,1:3]
print('conditions, overwritten as in MATLAB',len(data),duplicates)
def shrink(x):
 mu=x.mean(0);v=x.var(0,ddof=1)/len(x)
 # Estimate noise from repeated measures, leave DC alone (removed by image centering).
 return mu*(1-np.minimum(1,v/np.maximum(mu*mu,1e-10)))
def adapt(x):
 # Pilot 2 full repeats. Choose 128 coefficients from pilot. 6 further repeats on these alone.
 p=x[:2];u=p.mean(0);u[0]=0
 ids=np.argsort(abs(u))[-128:]
 a=shrink(p);a[ids]=shrink(x[:8,ids])
 return a
rows=[]
for (bg,fl),rec in sorted(data.items()):
 if set(rec)!=set(range(1,11)):print('skip',bg,fl,len(rec));continue
 for j in [0,1]:
    x=np.stack([rec[i][:,j] for i in range(1,11)])
    for name,q,code in [('original',5120,x.mean(0)),('half',2560,x[:5].mean(0)),('adaptive',2560,adapt(x)),('halfShrink',2560,shrink(x[:5])),('fullShrink',5120,shrink(x))]:
        img=np.flipud((H@code).reshape((16,16),order='F'))
        mse=np.mean((scale(img)-gt)**2)
        assert np.isfinite(mse)
        rows.append((bg,fl,j,name,q,mse,np.sqrt(mse)))
with open('photons.csv','w') as f:
 w=csv.writer(f);w.writerow('background fluctuation channel method reads mse rmse'.split());w.writerows(rows)
for j in [0,1]:
 b=np.array([r[-1] for r in rows if r[2]==j and r[3]=='original'])
 for m in ['original','half','adaptive','halfShrink','fullShrink']:
    a=np.array([r[-1] for r in rows if r[2]==j and r[3]==m])
    print(j,m,len(b),np.mean(a*a),np.mean(a),sum(a<=b),1-np.mean(a)/np.mean(b))
print('s,RSS KiB',time.perf_counter()-t,resource.getrusage(0).ru_maxrss)

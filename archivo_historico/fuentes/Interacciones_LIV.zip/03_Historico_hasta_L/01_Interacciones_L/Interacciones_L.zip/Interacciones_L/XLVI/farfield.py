import numpy as np,zipfile,io,time,resource
from scipy.linalg import hadamard
from skimage.restoration import denoise_tv_chambolle
t=time.perf_counter()
f=zipfile.ZipFile("Data.zip")
def get(k,x):
 s=next(z for z in f.namelist() if k in z and '/'+x in z and '.txt' in z)
 return np.loadtxt(io.BytesIO(f.read(s)))
H=get('Truth','HadamardPattern')
def inv(x):
 v=x.mean(0)
 return ((v-v.mean())@H).reshape(32,32)
def standard(y):return (y-y.mean())/y.std()
G=get('Truth','PMTSignal')
ga=set(map(tuple,get('4_A','PMTSignal')))
clean=G[[tuple(r) not in ga for r in G]]
print('nonoverlap GT',len(clean))
gt=standard(inv(clean))
def shrink(x):
 mu=x.mean(0);v=x.var(0,ddof=1)/len(x);r=mu-mu.mean()
 # Coefficients have nearly constant noise, estimate local energy using a robust noise floor.
 return r*(np.maximum(0,1-np.median(v)/np.maximum(r*r,1e-18)))
def denoise(img,x):
 # Hadamard propagation of variance into the image, uniform diagonal outside DC pixel
 sigma=np.sqrt((x.var(axis=0,ddof=1)/len(x)).sum())
 return denoise_tv_chambolle(img,weight=.65*sigma)
for k in ['4_A','4_B','4_C','4_D']:
 assert np.array_equal(H,get(k,'HadamardPattern'))
 x=get(k,'PMTSignal');assert x.shape==(35,1024)
 ref=get(k,'ReconImage_Patterns 35.txt')
 print('source',k,'corr',np.corrcoef(ref.ravel(),inv(x).ravel())[0,1], 'same rows as GT',len(set(map(tuple,x))&set(map(tuple,G))))
 for name,img in [('author',ref),('full',inv(x)),('half',inv(x[:17])),('halfShrink',inv(shrink(x[:17])[None])),('halfTV',denoise(inv(x[:17]),x[:17])),('fullTV',denoise(inv(x),x))]:
    print(k,name,np.sqrt(np.mean((standard(img)-gt)**2)))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)

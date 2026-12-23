from engine import *
import csv
def query(y):
 a=y[:,[0,1,2,3,5,6,7,8,9]].mean(1,keepdim=True)
 return F.conv2d(a,T.arange(1.,17.).reshape(1,1,4,4)/136,stride=4)
rng=np.random.default_rng(47)
with open('weighted.csv','w') as f:
 w=csv.writer(f);w.writerow(['name','type','band','response'])
 for j,(x,y,names,_) in enumerate(load('v0.parquet')):
    if j==10:break
    i=T.arange(len(y));b=T.tensor(rng.integers(10,size=len(y)));r=T.tensor(rng.integers(64,size=len(y)));c=T.tensor(rng.integers(32,size=len(y))*2)
    ref=(*sense(y),query(y))
    for k in ['single','pair','sameParity']:
        z=y.clone();z[i,b,r,c]+=512
        if k!='single':z[i,b,r,(c+1) if k=='pair' else (c^2)]-=512
        diff=T.stack([(v-u).abs().flatten(1).amax(1) for u,v in zip(ref,(*sense(z),query(z)))]).amax(0)
        w.writerows(zip(names,[k]*len(y),b.tolist(),diff.tolist()))

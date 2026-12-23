"""Use only settled outcomes. Calibrated losses include historical user CPU."""
import numpy as np,pandas as pd
from pathlib import Path
M=Path('Motor') if Path('Motor').exists() else Path('/mnt/data/Interacciones_XLIV/Motor')
A=pd.read_csv(M/'rivals.csv')
names=[r.split()[0] for r in open(M/'names.txt')]
# calibrated CPU microseconds per block. Counts and fixed0 are count and moment6 respectively.
menu=['fixed1','fixed0','Turbo','Deep']
cpu=np.array([10532,14158,17218,67161])/6413
def evaluate(x,price,penalty,ids):
 loss=x[:,ids]*price+cpu[ids]*penalty
 # Prior preference for cheapest CPU. Vote using all past settled blocks within a source.
 cum=loss.cumsum(axis=0)
 choices=np.vstack([cpu[ids]*penalty,cum[:-1]]).argmin(axis=1)
 ix=np.arange(len(loss))
 return (loss[ix,choices].sum(),loss.sum(axis=0).min(),x[ix,ids[choices]].sum(),np.bincount(ids[choices],minlength=4))
for p in [.01,10,10000]:
 for signed in (False,True):
    ids=np.arange(3+int(signed));out=[]
    for i,a in A.groupby('source'):
        x=a[menu].values
        v,b,q,t=evaluate(x,p,1,ids);out.append((v,b,q))
        print(p,signed,names[i],round(v,1),round(b,1),q,*t)
    print('TOTAL',p,signed,*np.sum(out,axis=0))

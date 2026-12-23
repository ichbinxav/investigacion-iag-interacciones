from photons import data,gt,H,scale,adapt
from skimage.restoration import denoise_tv_chambolle
import numpy as np
def image(x):return np.flipud((H@x).reshape(16,16,order='F'))
def rel(x):return np.sqrt(np.mean((scale(x)-gt)**2))
def smooth(x):
 a=image(x.mean(0))
 sigma=(np.sum(x.var(axis=0,ddof=1))/len(x))**.5
 return denoise_tv_chambolle(a,weight=.65*sigma)
for ch in [0,1]:
 a=[]
 for (bg,fl),rec in sorted(data.items()):
    x=np.stack([rec[i][:,ch] for i in range(1,11)])
    a.append([rel(v) for v in [image(x.mean(0)),image(x[:5].mean(0)),smooth(x[:5]),smooth(x),image(adapt(x))]])
 a=np.array(a);print(ch,a.mean(0),(a<=a[:,0:1]).sum(0))
 np.savetxt(f'controls{ch}.csv',a,delimiter=',',header='published,half,halfTV,fullTV,adaptive')

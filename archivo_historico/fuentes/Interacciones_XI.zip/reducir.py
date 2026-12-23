"""Preserve station inputs in centi-units for offline verification. CC BY 4.0."""
from datos import download
import numpy as np,pandas as pd
def reduce(key):
 out=[];extra=0
 for line in open(key+'.sha256'):
  sha,name=line.strip().split()
  p=download(name,'https://weather.bgc-jena.mpg.de/data/'+name,sha)
  cols=['rh (%)','VPmax (mbar)','Tdew (degC)','VPact (mbar)']
  d=pd.read_csv(p,encoding='latin1',low_memory=False)[cols].apply(pd.to_numeric,errors='coerce')
  x=d.to_numpy()
  mask=np.isfinite(x[:,[0,1,3]]).all(axis=1)&(x[:,[0,1,3]]>=0).all(axis=1)
  extra+=int(np.sum(~mask&(x[:,0]>=0)&(x[:,1]>=0)))
  v=x[mask]
  v[~np.isfinite(v)]=-10000
  assert abs(v*100-np.rint(v*100)).max()<1e-5
  out.append(np.rint(v*100).astype('i4'))
 print(key,'omissions without missing or negative input channels',extra)
 return np.concatenate(out)
np.savez_compressed('estaciones.npz',meteo=reduce('meteo'),saale=reduce('saale'))


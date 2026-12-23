from pathlib import Path
import numpy as np,zipfile,hashlib,gzip,csv,urllib.request,io
import pandas as pd
def download(name,url,sha):
 p=Path('/tmp/'+name)
 if not p.exists():urllib.request.urlretrieve(url,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return p
def datasets():
 p=download("power7.zip","https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip","9f84b46ade8a2d8e1286ec4b2b6c2987a45a755c59f263be3b3b3d10dfbda3ff")
 a=pd.read_csv(p,delimiter=';',na_values=['?'],usecols=range(2,9))
 ok=a.notna().all(axis=1);a=a[ok]
 y=np.rint(a.pop('Global_active_power').to_numpy()*1000).astype('i4')
 yield 'potencia',a.to_numpy(dtype='f4'),list(a.columns),y,[8000,7000,6000]
 del a
 p=download('forest9.zip','https://archive.ics.uci.edu/static/public/31/covertype.zip','89a975c2457cd48e824238ae43c5a3cb762e42c4b4078d9b44a4514055105f6d')
 with zipfile.ZipFile(p) as z,gzip.open(z.open('covtype.data.gz')) as f:
  a=pd.read_csv(f,header=None,dtype='i2').to_numpy()
 ii=np.random.default_rng(413).permutation(len(a));a=a[ii]
 yield 'bosque',a[:,:-1].astype('f4'),['altitud','orientacion','pendiente','agua_h','agua_v','via','sombra9','sombra12','sombra15','fuego']+['zona'+str(i+1) for i in range(4)]+['suelo'+str(i+1) for i in range(40)],(a[:,-1]==4).astype('i4'),[1]
 del a
 p=download('vuelosX.csv','https://vincentarelbundock.github.io/Rdatasets/csv/nycflights13/flights.csv','b791a2590c9167aa0bd3cb45af3f64101180878cf088c183eae4011e3a654f42')
 a=pd.read_csv(p).sort_values(['month','day','sched_dep_time','rownames']).dropna(subset=['arr_delay','dep_delay'])
 cols=['dep_delay','distance','hour','minute','flight','sched_arr_time','month']
 yield 'vuelos',a[cols].to_numpy(dtype='f4'),cols,a.arr_delay.to_numpy(dtype='i4'),[180,120,240]
def bike():
 p=download('bikeX.zip','https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip','b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401')
 with zipfile.ZipFile(p) as z:
  return [pd.read_csv(z.open(t+'.csv')) for t in ['hour','day']]


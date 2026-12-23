import pandas as pd,numpy as np,zipfile,io,sys
from pathlib import Path
src=Path(sys.argv[1])
def save(n,a,y):
 i=np.random.default_rng(515).permutation(len(a))
 assert np.array_equal(np.asarray(y)[i],np.load(n+'.npz')['y'])
 np.savez_compressed(n+'_aux.npz',a=pd.get_dummies(a,dummy_na=True).fillna(-999).to_numpy(float)[i])
a=pd.read_csv(src/'housing.csv'); save('inmobiliario',a.drop(columns='median_house_value'),a.median_house_value>=500000)
a=pd.read_csv(src/'diamonds.csv');save('joyeria',a.drop(columns=['price','rownames','Unnamed: 0'],errors='ignore'),a.price>=15000)
with zipfile.ZipFile(src/'wine.zip') as f:a=pd.concat([pd.read_csv(f.open(k),sep=';') for k in f.namelist() if k.endswith('.csv')])
save('vino',a.drop(columns='quality'),a.quality>=8)
with zipfile.ZipFile(src/'steel.zip') as f:a=np.loadtxt(f.open('Faults.NNA'))
save('acero',pd.DataFrame(a[:,:27]),a[:,30])
with zipfile.ZipFile(src/'bank.zip') as z, zipfile.ZipFile(io.BytesIO(z.read('bank.zip'))) as f:a=pd.read_csv(f.open('bank-full.csv'),sep=';')
save('banca',a.drop(columns='y'),a.y=='yes')
a=pd.read_csv(sys.argv[2]).sort_values(['month','day','sched_dep_time','rownames']).dropna(subset=['arr_delay','dep_delay'])
assert np.array_equal(a.arr_delay>=180,np.load('aviacion.npz')['y'])
def mins(t):return t//100*60+t%100
np.savez_compressed('aviacion_aux.npz',a=(mins(a.arr_time)-mins(a.sched_arr_time)).values%1440)

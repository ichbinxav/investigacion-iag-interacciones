import numpy as np,pandas as pd,glob
rows=[]
for f in sorted(glob.glob('MPI_Soil*.zip')):
 a=pd.read_csv(f,encoding='latin1',usecols=[4,7,10]).apply(pd.to_numeric,errors='coerce')
 assert [i[:6] for i in a]==['stb010','stc010','std010']
 x=a.to_numpy();v=x[(abs(x)<100).all(1)]
 print(f,len(x),len(v))
 rows.append(np.column_stack([np.full(len(v),int(f[9:13])),np.rint(v*100)]))
np.save('suelo.npy',np.vstack(rows).astype('i2'))

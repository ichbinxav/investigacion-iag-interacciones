import numpy as np,pandas as pd,glob
rows=[]
for f in sorted(glob.glob('../xiii/MPI_Soil*.zip')):
 a=pd.read_csv(f,encoding='latin1',usecols=[5,8,11]).apply(pd.to_numeric,errors='coerce')
 assert [i[:6] for i in a]==['stb030','stc030','std030']
 x=a.to_numpy();v=x[(abs(x)<100).all(1)]
 print(f,len(x),len(v))
 rows.append(np.column_stack([np.full(len(v),int(f.split('/')[-1][9:13])),np.rint(v*100)]))
np.save('nuevo.npy',np.vstack(rows).astype('i2'))

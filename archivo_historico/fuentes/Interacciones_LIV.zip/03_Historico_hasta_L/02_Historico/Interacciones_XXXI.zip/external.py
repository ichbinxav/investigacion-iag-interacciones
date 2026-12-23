from pathlib import Path
Path("nuevos").mkdir(exist_ok=True)
import numpy as np
from sklearn.datasets import load_sample_image
for name in ['flower','china']:
 a=load_sample_image(name+'.jpg').astype(int).reshape(-1,3)
 np.savez_compressed('nuevos/'+name+'.npz',x=a[:,1],y=(a[:,0]>=245).astype(int),split=0)
import matplotlib as mpl
from pathlib import Path
for name,key,cut in [('topobathy','topo',1000),('jacksboro_fault_dem','elevation',900)]:
 a=np.load(Path(mpl.get_data_path())/'sample_data'/(name+'.npz'))[key]
 np.savez_compressed('nuevos/'+name+'.npz',x=np.tile(np.arange(a.shape[1]),a.shape[0]),y=(a.ravel()>=cut).astype(int),split=0)

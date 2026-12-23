"""Rival B4. Ejecutar desde la copia de h120. Uso: programa SALIDA"""
import sys,os,json
sal=os.path.abspath(sys.argv[1]);sys.path.insert(0,os.getcwd())
from order import *
from PIL import Image
def tes(x):
    x=np.asarray(x).astype(np.int32)[8:,8:];h,w=np.array(x.shape)//16
    return x[:h*16,:w*16].reshape(h,16,w,16).transpose(0,2,1,3).reshape(-1,16,16).copy()
def claves(x):
    a,b,c,d=[y.reshape(len(x),256).astype(np.int64) for y in neighbors(x)];z=x.reshape(len(x),256).astype(np.int64)
    ea,eb,ec=z-a,z-b,z-c                 # errores ya pagados
    A,B,C=-ea,-eb,-ec;D=B                # vecinos relativos al valor real; D estimado
    P=[np.asarray(p) for p in predict(A,B,C,D)]   # predicción menos valor real
    return np.stack([np.abs(p) for p in P[4:]],-1)
data=data_all();sets=dict(data);ims=load_sample_images().images
hop=np.array(Image.open(Path(matplotlib.get_data_path())/'sample_data'/'grace_hopper.jpg'))
for nm,im in (('china',ims[0]),('flor',ims[1]),('hopper',hop)):
    for c in (0,2):sets[f'nuevo_{nm}_canal{c}']=tes(im[:,:,c])
o={}
for s,x in sets.items():
    v,_=features(x);o[s]=int(work(v,claves(x).astype(np.int64)).sum());print(s,o[s],flush=True)
o['TOTAL publicados']=sum(v for s,v in o.items() if not s.startswith('nuevo'));o['TOTAL nuevos']=sum(v for s,v in o.items() if s.startswith('nuevo'))
print(o);json.dump(o,open(sal,'w'),indent=1)

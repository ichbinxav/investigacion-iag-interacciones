"""H120: repetición y rivales sin memoria. Ejecutar desde la copia de h120. Uso: programa RIVALES.so SALIDA"""
import sys,os,json,ctypes,time,random
from statistics import median
sys.path.insert(0,os.getcwd());so,sal=map(os.path.abspath,sys.argv[1:3])
from actual import fun,ptr
from order import *
R=ctypes.CDLL(so);R.todo.argtypes=[ptr,ctypes.c_int,ptr];R.mejor_primero.argtypes=[ptr,ctypes.c_int,ctypes.c_int,ptr];R.mejor_primero.restype=ctypes.c_longlong
data=data_all();models={s:learn(*features(x)) for s,x in data.items()}
from PIL import Image
# datos no usados por el autor: canales rojo y azul de Hopper y las dos fotos, con la rejilla corrida 8 píxeles
def tes(x):
    x=np.asarray(x).astype(np.int32)[8:,8:];h,w=np.array(x.shape)//16
    return x[:h*16,:w*16].reshape(h,16,w,16).transpose(0,2,1,3).reshape(-1,16,16).copy()
hop=np.array(Image.open(Path(matplotlib.get_data_path())/'sample_data'/'grace_hopper.jpg'));ims=load_sample_images().images
sets={k:(x,[u for u in models if domain(u)!=domain(k)]) for k,x in data.items()}
vis=[u for u in models if domain(u)!='vision']
for nm,im in (('china',ims[0]),('flor',ims[1]),('hopper',hop)):
    for c in (0,2):sets[f'nuevo_{nm}_canal{c}']=(tes(im[:,:,c]),vis)
rng=random.Random(9120001);out={}
for s,(x,src) in sets.items():
    x=np.ascontiguousarray(x.astype(np.int32));v,_=features(x);best=v.sum(1).argmin(1)
    q=priority([models[u] for u in src]);sh=np.unique(q.astype(np.int32).sum(1),return_inverse=True)[1].astype(np.int16);mats=[q.T.copy()]*3+[sh]
    a=np.zeros(len(x),np.int32);c=a.copy();r={'n':len(x)};ts={k:[] for k in ('orden','suma','aprendido','compartido','todo')}
    for modo,nm in ((0,'mejor_primero'),(1,'cota_optima')):
        r[nm]=R.mejor_primero(x,len(x),modo,a);assert np.array_equal(a,best)
    for rep in range(-1,9):
        ks=list(ts);rng.shuffle(ks)
        for k in ks:
            t=time.perf_counter_ns()
            if k=='todo':R.todo(x,len(x),a)
            else:i=['orden','suma','aprendido','compartido'].index(k);r[k]=fun(x,len(x),mats[i],i,a,c)
            t=time.perf_counter_ns()-t;assert np.array_equal(a,best)
            if rep>=0:ts[k].append(t/1e6)
    r['ms']={k:round(min(t),3) for k,t in ts.items()};r['ms_mediana']={k:round(median(t),3) for k,t in ts.items()};out[s]=r;print(s,r,flush=True)
for g,f in (('publicados',lambda s:not s.startswith('nuevo')),('nuevos',lambda s:s.startswith('nuevo'))):
    z=[r for s,r in out.items() if f(s)];t={k:sum(r[k] for r in z) for k in ('n','orden','suma','aprendido','compartido','mejor_primero','cota_optima')}
    for c in ('ms','ms_mediana'):t[c]={k:round(sum(r[c][k] for r in z),2) for k in z[0][c]}
    for k in ('aprendido','mejor_primero','cota_optima'):t['ahorro_%_'+k]=round(100*(1-t[k]/t['suma']),3)
    out['TOTAL '+g]=t;print(g,t)
json.dump(out,open(sal,'w'),indent=1)

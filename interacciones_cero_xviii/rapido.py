from init import *
from dinamico import Index
import hashlib,importlib.util
def klass(v):
    sp=importlib.util.spec_from_file_location(v,base.parent/('interacciones_cero_'+v)/'motor.py')
    module=importlib.util.module_from_spec(sp);sp.loader.exec_module(module)
    return module.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
# Sample 32 initial states per partition, repeated for stable timing, independent of answers.
X=[]
for name in ['fresh','audit']:
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        X.append(x.copy())
X=np.stack(X)
res={}
ref=np.stack([klass('xvi')(W,u).ask(X[0],direct=True)[:3]]) # initial smoke
for rotate in (False,True):
    for bits in (4,8):
        t=time.perf_counter();a=Index(W,u,rotate=rotate,bits=bits);setup=time.perf_counter()-t
        for mode in (0,3):
            times=[];cnt=np.zeros(13,'i8')
            for rep in range(4):
                t=time.perf_counter();out=np.stack([a.ask(x,mode) for x in X]);times.append(time.perf_counter()-t);cnt+=out[:,4:].sum(0)
            h=hashlib.sha256(out[:,:3].tobytes()).hexdigest()
            key=f'{rotate}-{bits}-{mode}'
            res[key]=dict(setup=setup,times=times,counts=cnt.tolist(),hash=h)
            print(key,res[key],flush=True)
        del a
a=klass('xv')(W,u)
t=time.perf_counter();out=np.stack([a.ask(x[None])[0][0,:3] for _ in range(4) for x in X]);res['xv']=dict(time=time.perf_counter()-t,hash=hashlib.sha256(out[-len(X):].tobytes()).hexdigest())
assert len({d['hash'] for d in res.values()})==1
(base/'rapido.json').write_text(json.dumps(res,indent=2));print(res['xv'])

from init import *
import importlib.util,hashlib
from dinamico import Index
def klass(v):
    sp=importlib.util.spec_from_file_location(v,base.parent/('interacciones_cero_'+v)/'motor.py')
    module=importlib.util.module_from_spec(sp);sp.loader.exec_module(module)
    return module.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
engines={};res={'setup':{}}
for v,c in [('xv',klass('xv')),('xvi',klass('xvi')),('xvii',klass('xvii')),('xviii',Index),('xviii4',lambda W,u:Index(W,u,bits=4))]:
    t=time.perf_counter();engines[v]=c(W,u);res['setup'][v]=time.perf_counter()-t
    print(v,res['setup'][v],flush=True)
ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
for name in ['fresh','audit']:
    s={};ids=[]
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            result={}
            for mode in np.roll(list(engines),j%5):
                t=time.perf_counter()
                if mode=='xv':a,b=engines[mode].ask(x[None]);r=a[0,:3];cnt=[b[1],b[0]]
                elif mode=='xvi':a=engines[mode].ask(x);r=a[:3];cnt=a[4:8]
                elif mode in ("xviii","xviii4"):a=engines[mode].ask(x,4);r=a[:3];cnt=a[4:]
                else:a=engines[mode].ask(x);r=a[:3];cnt=a[4:]
                elapsed=time.perf_counter()-t
                if mode not in s:s[mode]=dict(times=0.,counts=np.zeros(len(cnt),'i8'))
                s[mode]['times']+=elapsed;s[mode]['counts']+=cnt
                result[mode]=r.copy()
            y=result['xviii']
            assert all(np.array_equal(a,y) for a in result.values()),result
            ids.append(y)
            if j<31:x=red.step(int(y[0]),16+j)
    h=hashlib.sha256(np.stack(ids).tobytes()).hexdigest();assert h==ref[name]['hash']
    res[name]={v:dict(times=d['times'],counts=d['counts'].tolist()) for v,d in s.items()}
    res[name]['hash']=h
    print(name,res[name],flush=True);(base/'dinamico.json').write_text(json.dumps(res,indent=2))

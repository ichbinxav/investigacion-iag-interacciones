from init import *
from variante import Index
import importlib.util,hashlib
sp=importlib.util.spec_from_file_location('prev',base.parent/'interacciones_cero_xiv/motor.py')
prev=importlib.util.module_from_spec(sp);sp.loader.exec_module(prev)
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
t=time.perf_counter();old=prev.Index(W,u);s=time.perf_counter();new=Index(W,u)
res=dict(setup=[s-t,time.perf_counter()-s])
for name in ['fresh','audit']:
    totals=np.zeros((2,4),'i8');times=[0.,0.];ids=[]
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            for mode in [j%2,1-j%2]:
                t=time.perf_counter()
                if mode:y=new.ask(x)
                else:a=old.ask(x)
                times[mode]+=time.perf_counter()-t
            assert np.array_equal(a[:3],y[:3])
            totals[0]+=a[4:8];totals[1]+=y[4:8];ids.append(y[:3].copy())
            if j<31:x=red.step(int(y[0]),16+j)
    h=hashlib.sha256(np.stack(ids).tobytes()).hexdigest()
    assert h==json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())[name]['hash']
    res[name]=dict(counts=totals.tolist(),times=times,hash=h)
    print(res,flush=True);(base/'pares.json').write_text(json.dumps(res,indent=2))

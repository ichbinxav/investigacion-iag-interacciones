from init import *
from motor import Index
import hashlib,importlib.util
def prior(name):
    sp=importlib.util.spec_from_file_location(name,base.parent/('interacciones_cero_'+name)/'motor.py')
    p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p);return p.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
res={'setup':{}}
objs={}
for name,cls in [('xv',prior('xv')),('xvi',prior('xvi')),('xvii',Index)]:
    t=time.perf_counter();objs[name]=cls(W,u);res['setup'][name]=time.perf_counter()-t
    print(name,res['setup'][name],flush=True)
ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
for name in ['fresh','audit']:
    s=np.zeros(6,'i8');times=dict.fromkeys(objs,0.);ids=[];oldcounts=np.zeros((2,2),'i8')
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            for mode in np.roll(list(objs),j%3):
                t=time.perf_counter()
                if mode=='xv':a,b=objs[mode].ask(x[None]);r=a[0,:3];oldcounts[0]+=[b[1],b[0]]
                elif mode=='xvi':a=objs[mode].ask(x);r=a[:3];oldcounts[1]+=a[[4,5]]
                else:y=objs[mode].ask(x);r=y[:3];s+=y[4:]
                times[mode]+=time.perf_counter()-t
                if mode=='xvi':r0=r.copy()
                elif mode=='xv':r1=r.copy()
            assert np.array_equal(r0,y[:3]) and np.array_equal(r1,y[:3])
            ids.append(y[:3].copy())
            if j<31:x=red.step(int(y[0]),16+j)
    h=hashlib.sha256(np.stack(ids).tobytes()).hexdigest();assert h==ref[name]['hash']
    res[name]=dict(steps=len(ids),counts=s.tolist(),oldcounts=oldcounts.tolist(),times=times,hash=h)
    print(res,flush=True);(base/"resultados.json").write_text(json.dumps(res,indent=2))

from init import *
from motor import Index
import hashlib,importlib.util
def prior(name):
    sp=importlib.util.spec_from_file_location(name,base.parent/'interacciones_cero_xviii'/(name+'.py'))
    p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p);return p.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
res={'setup':{}}
objs={}
for name,cls in [('xviii',prior('planos')),('temporal',prior('temporal')),('xix5',lambda W,u:Index(W,u,5)),('xix6',lambda W,u:Index(W,u,6)),('xix3',lambda W,u:Index(W,u,3)),('xix8',lambda W,u:Index(W,u,8))]:
    t=time.perf_counter();objs[name]=cls(W,u);res['setup'][name]=time.perf_counter()-t
    print(name,res['setup'][name],flush=True)
ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
for name in ['fresh','audit']:
    s={};ids=[]
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            result={}
            for mode in np.roll(list(objs),j%len(objs)):
                t=time.perf_counter();a=objs[mode].ask(x);r=a[:3];cnt=a[4:];d=time.perf_counter()-t
                if mode not in s:s[mode]=dict(times=0.,counts=np.zeros(len(cnt),'i8'))
                s[mode]['times']+=d;s[mode]['counts']+=cnt;result[mode]=r.copy()
            y=result['xviii'];assert all(np.array_equal(a,y) for a in result.values()),result
            ids.append(y)
            if j<31:x=red.step(int(y[0]),16+j)
    h=hashlib.sha256(np.stack(ids).tobytes()).hexdigest();assert h==ref[name]['hash']
    res[name]={v:dict(times=d['times'],counts=d['counts'].tolist()) for v,d in s.items()};res[name]['hash']=h
    print(name,res[name],flush=True);(base/'resultados.json').write_text(json.dumps(res,indent=2))

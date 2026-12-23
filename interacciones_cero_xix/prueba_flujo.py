from init import *
from flujo import Index
import hashlib,importlib.util
def prior(name):
    sp=importlib.util.spec_from_file_location(name,base.parent/'interacciones_cero_xviii'/(name+'.py'))
    p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p);return p.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
res={'setup':{}}
objs={}
for name,cls in [('xviii',lambda:prior('planos')(W,u)),('nativo1',lambda:Index(m,1)),('nativo6',lambda:Index(m,6))]:
    t=time.perf_counter();objs[name]=cls();res['setup'][name]=time.perf_counter()-t
    print(name,res['setup'][name],flush=True)
t=time.perf_counter()
for i,w in enumerate(W):
    a=objs['nativo1'].reconstruct(i)
    assert np.array_equal(a.view('u4'),w.view('u4')), (i,np.max(abs(a-w)), np.count_nonzero(a.view('u4')!=w.view('u4')))
res["payload"]=objs["nativo1"].payload;res["exceptions"]=objs["nativo1"].exceptions;res["bitwise_rows"]=len(W);res['audit_seconds']=time.perf_counter()-t
print('bitwise',res['bitwise_rows'],res['audit_seconds'],flush=True)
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
    print(name,res[name],flush=True);(base/'flujo.json').write_text(json.dumps(res,indent=2))

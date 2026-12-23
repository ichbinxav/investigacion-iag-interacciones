from init import *
from planos_v1 import Index
import hashlib,importlib.util
def klass(v):
    sp=importlib.util.spec_from_file_location(v,base.parent/('interacciones_cero_'+v)/'motor.py')
    module=importlib.util.module_from_spec(sp);sp.loader.exec_module(module);return module.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
engines={};res={'setup':{}}
for v,c in [('xv',klass('xv')),('xvi',klass('xvi')),('xvii',klass('xvii')),('xviii',Index)]:
    t=time.perf_counter();engines[v]=c(W,u);res['setup'][v]=time.perf_counter()-t;print(v,res['setup'][v],flush=True)
ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
for name in ['fresh','audit']:
    data=np.load(iv/(name+'.npy'));res[name]={}
    for v in (['xviii','xvii','xvi','xv','directo'] if name=='fresh' else ['directo','xv','xvi','xvii','xviii']):
        m=engines['xviii' if v=='directo' else v];head=0;ys=[];counts=None
        start=time.perf_counter()
        for seq in data:
            for j in range(16):x=red.step(seq[j],j)
            for j in range(32):
                t=time.perf_counter()
                if v=='xv':a,b=m.ask(x[None]);y=a[0,:3];cnt=[b[1],b[0]]
                elif v=='directo':a=m.ask(x,mode=2);y=a[:3];cnt=a[4:]
                else:a=m.ask(x);y=a[:3];cnt=a[4:]
                head+=time.perf_counter()-t
                if counts is None:counts=np.zeros(len(cnt),'i8')
                counts+=cnt;ys.append(y.copy())
                if j<31:x=red.step(int(y[0]),16+j)
        total=time.perf_counter()-start
        h=hashlib.sha256(np.stack(ys).tobytes()).hexdigest();assert h==ref[name]['hash']
        r=dict(seconds=total,head=head,counts=counts.tolist(),hash=h)
        print(name,v,r,flush=True);res[name][v]=r
        (base/'generacion_v1.json').write_text(json.dumps(res,indent=2))

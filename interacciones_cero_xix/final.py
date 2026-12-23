from pathlib import Path
import numpy as np,sys,os,time,json,hashlib,importlib.util,tempfile,resource
base=Path.cwd();iv=base.parent/'interacciones_cero_iv';wl=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(wl),str(iv)]
os.chdir(wl)
from model import Model
from modelo import Red
from persistente import Index,save_bound,load_bound,sha256
m=Model(70,'safe');red=Red(m)
def prior():
    sp=importlib.util.spec_from_file_location('xviii',base.parent/'interacciones_cero_xviii/planos.py')
    p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p);return p.Index
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
res={'setup':{}}
with tempfile.TemporaryDirectory() as d:
    sidecar=Path(d)/'wl70.ic19'
    t=time.perf_counter();a=Index(m,1);res['build_from_compressed']=time.perf_counter()-t
    t=time.perf_counter();manifest=save_bound(a,sidecar,wl/'70_safe.bin');res['save_and_hash']=time.perf_counter()-t
    res['manifest']=manifest;res['exceptions']=a.exceptions;del a
    expected=manifest['checkpoint_sha256']
    objs={}
    t=time.perf_counter();objs['xix']=load_bound(sidecar,expected,1,verify=False);res['setup']['xix']=time.perf_counter()-t
    t=time.perf_counter();objs['xix6']=load_bound(sidecar,expected,6,verify=False);res['setup']['xix6']=time.perf_counter()-t
    t=time.perf_counter();v=load_bound(sidecar,expected,1,verify=True);res['load_with_full_hash']=time.perf_counter()-t;del v
    res['logical_sidecar_metadata_bytes']=manifest['size']-50304*512*3//4
    res['metadata_allocated_bytes']=objs['xix'].metadata
    t=time.perf_counter();W=np.vstack([w for _,w in m.stream('embed_out.weight')]);res['dense_decode']=time.perf_counter()-t
    t=time.perf_counter();objs['xviii']=prior()(W,u);res['xviii_build']=time.perf_counter()-t
    res['setup']['xviii']=res['dense_decode']+res['xviii_build'];res['setup']['directo']=res['dense_decode']
    for i,w in enumerate(W):
        assert np.array_equal(objs['xix'].reconstruct(i).view('u4'),w.view('u4')),(i,)
    res['bitwise_rows']=len(W);print('setup',res,flush=True)
    ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
    for name in ['fresh','audit']:
        data=np.load(iv/(name+'.npy'));res[name]={}
        for v in (['xix','xix6','xviii','directo'] if name=='fresh' else ['directo','xviii','xix6','xix']):
            engine=objs['xviii' if v=='directo' else v];head=0;ys=[];counts=None
            start=time.perf_counter()
            for seq in data:
                for j in range(16):x=red.step(seq[j],j)
                for j in range(32):
                    t=time.perf_counter();a=engine.ask(x,mode=2) if v=='directo' else engine.ask(x);y=a[:3];cnt=a[4:];head+=time.perf_counter()-t
                    if counts is None:counts=np.zeros(len(cnt),'i8')
                    counts+=cnt;ys.append(y.copy())
                    if j<31:x=red.step(int(y[0]),16+j)
            total=time.perf_counter()-start;h=hashlib.sha256(np.stack(ys).tobytes()).hexdigest();assert h==ref[name]['hash']
            r=dict(seconds=total,head=head,counts=counts.tolist(),hash=h)
            print(name,v,r,flush=True);res[name][v]=r
            (base/'final.json').write_text(json.dumps(res,indent=2))
    # Shifted contexts: not sealed exams, different position from principal test.
    count=0;ids=[]
    for name in ['fresh','audit']:
        for seq in np.load(iv/(name+'.npy')):
            for j in range(16):x=red.step(seq[80+j],j)
            a=objs['xviii'].ask(x,mode=2)[:3]
            assert np.array_equal(a,objs['xix'].ask(x)[:3])
            assert np.array_equal(a,objs['xix6'].ask(x)[:3])
            ids.append(a);count+=1
    res['shifted']=dict(positions='80:96 historical texts, not holdout',count=count,hash=hashlib.sha256(np.stack(ids).tobytes()).hexdigest())
    (base/'final.json').write_text(json.dumps(res,indent=2));print('shifted',res['shifted'],flush=True)

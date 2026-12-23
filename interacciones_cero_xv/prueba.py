from init import *
import importlib.util,copy,hashlib
from motor import Index
sp=importlib.util.spec_from_file_location('xiv',base.parent/'interacciones_cero_xiv/motor.py')
xiv=importlib.util.module_from_spec(sp);sp.loader.exec_module(xiv)
ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
res={}
for tag,cls in [('XV',Index),('XIV',xiv.Index)]:
    start=time.perf_counter()
    u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4)
    engine=cls(W,u)
    res[tag]=time.perf_counter()-start
    if tag=='XV':new=engine
    else:old=engine
for name in ['fresh','audit']:
    data=np.load(iv/(name+'.npy'));res[name]={}
    modes=['XIV','individual','lote','directo']
    for mode in (modes if name=='fresh' else modes[::-1]):
        size=1 if mode in ('XIV','individual') else 8
        elapsed=0.;stats=np.zeros(5,'i8');out=[];different=0
        start=time.perf_counter()
        for s in range(0,len(data),size):
            seqs=data[s:s+size];reds=[];tokens=[]
            for seq in seqs:
                r=copy.copy(red);r.cache=np.empty_like(red.cache);reds.append(r)
                for j in range(15):r.step(seq[j],j)
            ids=seqs[:,15]
            for j in range(32):
                X=np.stack([r.step(int(i),15+j) for r,i in zip(reds,ids)])
                t=time.perf_counter()
                if mode=='XIV':
                    a=old.ask(X[0]);y=a[:3][None];stats[:2]+=[a[5],a[4]]
                elif mode=='directo':
                    z=X@W.T;rows=np.arange(len(X));y=np.empty((len(X),3),'i4')
                    for l in range(3):
                        y[:,l]=z.argmax(1);z[rows,y[:,l]]=-np.inf
                else:
                    a,c=new.ask(X);y=a[:,:3];stats+=c
                elapsed+=time.perf_counter()-t
                tokens.append(y.copy());ids=y[:,0]
            out.append(np.stack(tokens,axis=1))
        wall=time.perf_counter()-start
        result=np.concatenate(out)
        h=hashlib.sha256(result.tobytes()).hexdigest()
        if mode!='directo':
            assert h==ref[name]['hash']
            truth=result
        else:direct=result
        res[name][mode]=dict(seconds=wall,head=elapsed,counts=stats.tolist(),hash=h)
        print(name,mode,res[name][mode],flush=True)
    res[name]['diff_order']=int(np.any(truth!=direct,axis=2).sum())
    res[name]['diff_first']=int((truth[:,:,0]!=direct[:,:,0]).sum())
    (base/'resultados.json').write_text(json.dumps(res,indent=2))

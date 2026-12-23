from init import *
from motor import Index
import importlib.util,hashlib
sp=importlib.util.spec_from_file_location('xi',base.parent/'interacciones_cero_xiii/motor.py')
xi=importlib.util.module_from_spec(sp);sp.loader.exec_module(xi)
t=time.perf_counter();old=xi.Index(W,u);s=time.perf_counter();new=Index(W,u)
res=dict(setup=[s-t,time.perf_counter()-s])
for name in ['fresh','audit']:
    sums=np.zeros(7,'i8');times=[0.,0.];ids=[];N=0;tails=[];control=0;calls=0;cut=0
    for seq in np.load(iv/(name+'.npy')):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            for mode in [N%2,1-N%2]:
                t=time.perf_counter()
                if mode:y=new.ask(x)
                else:a=old.ask(x)
                times[mode]+=time.perf_counter()-t
            assert np.array_equal(a[:3],y[:3])
            calls+=int(a[7]);cut+=int(a[6]);control+=int(a[4]);sums+=y[3:];tails.append(int(y[6]));ids.append(y[:3].copy());N+=1
            if j<31:x=red.step(int(y[0]),16+j)
    h=hashlib.sha256(np.stack(ids).tobytes()).hexdigest()
    assert h==json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())[name]['hash']
    res[name]=dict(steps=N,sums=sums.tolist(),times=times,tail=[min(tails),float(np.median(tails)),max(tails)],old=control,oldcalls=calls,oldcut=cut,hash=h)
    print(res,flush=True);(base/'resultados.json').write_text(json.dumps(res,indent=2))

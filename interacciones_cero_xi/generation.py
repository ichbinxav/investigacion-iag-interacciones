"""Tiempos de generación individual sin reutilizar estados entre modos."""
from control import *
from motor import Index
import hashlib
t=time.perf_counter();index=Index(W,u)
res=dict(setupXI=time.perf_counter()-t,setupIX=setup)
ref=json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())
for name,modes in [('fresh',['direct','IX','XI']),('audit',['XI','IX','direct'])]:
    data=np.load(iv/(name+'.npy'));res[name]={}
    for mode in modes:
        t=time.perf_counter();arr=[]
        for seq in data:
            for j in range(16):x=red.step(seq[j],j)
            for j in range(32):
                y=index.ask(x) if mode=='XI' else query(x,mode=='IX')
                arr.append(y[:3].copy())
                if j<31:x=red.step(int(y[0]),16+j)
        res[name][mode]=time.perf_counter()-t
        assert hashlib.sha256(np.stack(arr).tobytes()).hexdigest()==ref[name]['hash']
        print(name,mode,res[name][mode],flush=True)
    (base/'generation.json').write_text(json.dumps(res,indent=2))

from control import *
from motor import Index
t=time.perf_counter();index=Index(W,u);build=time.perf_counter()-t
res=dict(setup=build,setupIX=setup)
for f in ['fresh','audit']:
    data=np.load(iv/(f+'.npy'));times=np.zeros(4);counts=np.zeros(3,'i8')
    steps=small=0;ys=[]
    for seq in data:
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            for mode in np.roll(np.arange(4),steps%4):
                t=time.perf_counter()
                if mode==0:y=index.ask(x)
                elif mode==1:z=query(x)
                elif mode==2:w=index.ask(x,True)
                else:a=query(x,False)
                times[mode]+=time.perf_counter()-t
            assert np.array_equal(w[:3],y[:3]) and np.array_equal(w[:3],z[:3]) and np.array_equal(w[:3],a[:3])
            ys.append(y[:3].copy());counts+=y[3:];steps+=1;small+=int(y[4]<N-64)
            if j<31:x=red.step(int(y[0]),16+j)
    import hashlib
    digest=hashlib.sha256(np.stack(ys).tobytes()).hexdigest()
    assert digest==json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())[f]['hash']
    res[f]=dict(steps=steps,times=times.tolist(),counts=counts.tolist(),skipped_any=small,digest=digest)
    print(res,flush=True);(base/'bench.json').write_text(json.dumps(res,indent=2))

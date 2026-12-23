from engine import *
import copy
reds=[copy.copy(red) for _ in range(8)]
for r in reds:r.cache=np.empty_like(red.cache)
res=dict(setup=setup,extra=extra)
for f in ['fresh','audit']:
    data=np.load(iv/(f+'.npy'));times=np.zeros(4);counts=np.zeros(2,dtype=int);fails=0;single=0
    for s in range(0,len(data),8):
        seqs=data[s:s+8];n=len(seqs)
        for k,r in enumerate(reds):
            for j in range(15):r.step(seqs[k%n,j],j)
        ids=[seqs[k%n,15] for k in range(8)]
        for j in range(32):
            X=np.stack([r.step(int(i),15+j) for r,i in zip(reds,ids)])
            for mode in np.roll(np.arange(4),j%4):
                t=time.perf_counter()
                if mode==0:y,c,h=many(X)
                if mode==1:z=np.stack([query(x) for x in X[:n]])
                if mode==2:w=np.stack([query(x,False)[:3] for x in X[:n]])
                if mode==3:
                    a=X[:n]@W.T
                    b=np.argpartition(a,-3,axis=1)[:,-3:]
                    p=np.take_along_axis(b,np.argsort(-np.take_along_axis(a,b,axis=1)),axis=1)
                times[mode]+=time.perf_counter()-t
            assert np.array_equal(w,y[:n]) and np.array_equal(w,z[:,:3])
            single+=int(np.sum(np.any(w!=p,axis=1)))
            counts+=c;fails+=int(h);ids=y[:,0]
    res[f]=dict(steps=len(data)*32,times=times.tolist(),counts=counts.tolist(),fallback=fails,fp32_diff=single)
    print(res,flush=True);(base/'bench.json').write_text(json.dumps(res,indent=2))

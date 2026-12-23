from engine import *
import copy,hashlib
res=dict(setup=setup,extra=extra)
for f in ['fresh','audit']:
    data=np.load(iv/(f+'.npy'));res[f]={}
    for mode in (['X','IX'] if f=='fresh' else ['IX','X']):
        t=time.perf_counter();outputs=[]
        for s in range(0,len(data),8):
            seqs=data[s:s+8];n=len(seqs);reds=[]
            for seq in seqs:
                r=copy.copy(red);r.cache=np.empty_like(red.cache);reds.append(r)
                for j in range(15):r.step(seq[j],j)
            ids=seqs[:,15]
            group=[]
            for j in range(32):
                X=np.stack([r.step(int(i),15+j) for r,i in zip(reds,ids)])
                if mode=='X':
                    if n<8:X=np.vstack([X,X[:8-n]])
                    y=many(X)[0][:n]
                else:y=np.stack([query(x)[:3] for x in X])
                group.append(y);ids=y[:,0]
            outputs.append(np.stack(group,axis=1))
        res[f][mode]=time.perf_counter()-t
        h=hashlib.sha256(np.concatenate(outputs).tobytes()).hexdigest()
        assert h==json.loads((base.parent/'interacciones_cero_ix/controls.json').read_text())[f]['hash']
        print(f,mode,res[f][mode],flush=True)
    (base/'complete.json').write_text(json.dumps(res,indent=2))

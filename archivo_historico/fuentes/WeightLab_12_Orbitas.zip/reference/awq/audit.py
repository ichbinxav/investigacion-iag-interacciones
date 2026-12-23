"""Offline inspection of structure, logged ranges and per-token predictions."""
import argparse, hashlib, json, re
from collections import Counter
import numpy as np
from data import HERE, REV, parts, params, sizes, tensors, tables, samples

def logentries(path):
    logs={}
    for line in path.read_text().splitlines():
        p,i,a,b,h=line.split()
        assert p not in logs and re.fullmatch('[a-f0-9]{64}',h)
        assert parts[p]==(int(i),int(a),int(b))
        logs[p]=h
    assert logs.keys()==parts.keys()
    return logs

def inspect(directory,ref=None):
    logged=logentries(directory/'download.log')
    if ref is not None:
        assert logged == logentries(ref/'download.log')
    shared=[]
    for line in (HERE/'gptq_ranges.log').read_text().splitlines():
        name,_,a,b,digest=line.split()
        assert name[0] in 'EH' and name in logged and name not in shared
        _,lo,hi=parts[name]
        assert hi-lo==int(b)-int(a)
        if digest==logged[name]: shared.append(name)
    inputs=(HERE/'a1',HERE/'a2',HERE/'config.json',HERE.parent/'model.py',
            HERE.parent/'test7.npy',HERE.parent/'extra.npy')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    counts=Counter()
    for k,(i,a,b,shape,dt) in tensors.items():
        counts['vocabulary' if k in tables else k.rsplit('.',1)[-1]]+=b-a
    counts['headers']=sum((HERE/f'a{j}').stat().st_size for j in sizes)
    assert sum(counts.values())==sum(sizes.values())
    packed=sum(counts[k] for k in ('qweight','qzeros','scales'))
    assert packed*8/(counts['qweight']*2)==4.15625
    checked=[int(m) for m in re.findall(r'checked=(\d+)',(directory/'inference.log').read_text())]
    assert len(checked)==28 and sum(checked)*64==counts['qweight']*2
    details={'revision':REV,'inputs_sha256':hashes,'parameters':params,'bytes':dict(counts),
        'safetensors_bytes':sum(sizes.values()),'bpw':8*sum(sizes.values())/params,
        'ranges':len(parts),'range_bytes':sum(b-a for i,a,b in parts.values()),
        'values_checked':sum(checked),'gptq_equal_vocabulary_ranges':shared}
    for j,key in enumerate(('main','extra')):
        z=np.load(directory/f'score_{key}.npz')
        ids=samples()[8*j:8*j+8]
        assert z['names'].tolist()==['awq']
        assert np.array_equal(ids,z['ids']) and np.array_equal(z['labels'],ids[:,1:].ravel())
        for field in ('loss','acc','pred','conf'):assert z[field].shape==(1,1024)
        assert np.array_equal(z['pred']==z['labels'],z['acc'])
        assert np.isfinite(z['loss']).all() and (z['loss']>=0).all()
        assert ((z['conf']>0)&(z['conf']<=1)).all()
        assert (np.exp(-z['loss'])<=z['conf']+1e-6).all()
        reference=HERE.parent/f'score_{key}.npz'
        if reference.exists():
            g=np.load(reference)
            assert np.array_equal(g['labels'],z['labels'])
        details[key]={'predictions':z['loss'].size, 'ppl':float(np.exp(z['loss'].mean())),
             'nll':float(z['loss'].mean()),'hits':int(z['acc'].sum()),
             'nll_per_window':z['loss'].reshape(8,128).mean(axis=1).tolist()}
    return details

if __name__=='__main__':
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument('--compare',type=Path)
    p.add_argument('--dir',type=Path,default=HERE)
    args=p.parse_args()
    print(json.dumps(inspect(args.dir,args.compare),indent=2))

"""Read-only validation of the GPTQ controls against WL10 and their labels."""
import argparse, collections, hashlib, json, re
from pathlib import Path
import numpy as np
from data import HERE, REV, parts, params, sizes, tensors, tables, samples, known

def inspect(directory):
    logs={}
    by_source=collections.Counter()
    for line in (directory/'download.log').read_text().splitlines():
        p,i,a,b,h,src=line.split()
        assert p not in logs and known[p]==h and re.fullmatch('[a-f0-9]{64}',h)
        assert parts[p]==(int(i),int(a),int(b)) and src in ('cache','network')
        by_source[src]+=int(b)-int(a)
        logs[p]=h
    assert logs==known
    inputs=(HERE/'g1',HERE/'g2',HERE/'config.json',HERE/'ranges10.log',HERE.parent/'model.py',
            HERE.parent/'test7.npy',HERE.parent/'extra.npy',HERE.parent/'GPTQ.npz')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    counts=collections.Counter()
    for k,(i,a,b,shape,dt) in tensors.items():
        counts['vocabulary' if k in tables else k.rsplit('.',1)[-1]]+=b-a
    counts['headers']=sum((HERE/f'g{j}').stat().st_size for j in sizes)
    assert sum(counts.values())==sum(sizes.values())
    packed=sum(counts[k] for k in ('qweight','qzeros','scales','g_idx'))
    checked=[int(m) for m in re.findall(r'checked=(\d+)',(directory/'inference.log').read_text())]
    assert len(checked)==28 and sum(checked)*64==counts['qweight']*2
    details={'revision':REV,'inputs_sha256':hashes,'parameters':params,'bytes':dict(counts),
        'safetensors_bytes':sum(sizes.values()),'bpw':8*sum(sizes.values())/params,
        'projection_bpw':packed*8/(2*counts['qweight']),
        'ranges':len(parts),'range_bytes':sum(b-a for i,a,b in parts.values()),
        'bytes_by_source':dict(by_source),'values_checked':sum(checked)}
    for j,key in enumerate(('main','extra')):
        z=np.load(directory/f'score_{key}.npz')
        ids=samples()[8*j:8*j+8]
        assert z['names'].tolist()==['nominal']
        assert np.array_equal(ids,z['ids']) and np.array_equal(z['labels'],ids[:,1:].ravel())
        for field in ('loss','acc','pred','conf'):assert z[field].shape==(1,1024)
        assert np.array_equal(z['pred']==z['labels'],z['acc'])
        assert np.isfinite(z['loss']).all() and (z['loss']>=0).all()
        assert ((z['conf']>0)&(z['conf']<=1)).all()
        assert (np.exp(-z['loss'])<=z['conf']+1e-6).all()
        details[key]={'predictions':z['loss'].size, 'ppl':float(np.exp(z['loss'].mean())),
             'nll':float(z['loss'].mean()),'hits':int(z['acc'].sum()),
             'nll_per_window':z['loss'].reshape(8,128).mean(axis=1).tolist()}
        other=HERE.parent/'awq'/f'score_{key}.npz'
        if other.exists():
            awq=np.load(other)
            for field in ('ids','labels'):assert np.array_equal(z[field],awq[field])
            details[key]['awq_ppl']=float(np.exp(awq['loss'].mean()))
        if key=='main':
            ref=np.load(HERE.parent/'GPTQ.npz')
            assert np.array_equal(z['labels'],ref['labels'])
            i=ref['names'].tolist().index('nominal')
            delta=z['loss'][0]-ref['loss'][i]
            details['wl10_comparison']={
                'ppl':float(np.exp(ref['loss'][i].mean())),
                'max_abs_delta_nll':float(np.abs(delta).max()),
                'mean_abs_delta_nll':float(np.abs(delta).mean()),
                'max_abs_delta_conf':float(np.abs(z['conf'][0]-ref['conf'][i]).max()),
                'changed_predictions':int((z['pred'][0]!=ref['pred'][i]).sum()),
                'changed_hits':int((z['acc'][0]!=ref['acc'][i]).sum())}
    return details

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dir',type=Path,default=HERE)
    print(json.dumps(inspect(p.parse_args().dir),indent=2))

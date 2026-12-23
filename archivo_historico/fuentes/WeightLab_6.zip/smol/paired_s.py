"""Description of paired loss and accuracy differences on fixed windows."""
import json,sys,hashlib,os
os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='2'
import numpy as np
from pathlib import Path
src=Path('s')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compare(tags):
    rows={}
    for tag in ['bf16','fb','plain',*tags]:
        data=json.loads((src/(tag+'_test.json')).read_text())
        x=np.array(data['samples'])
        assert x.shape==(32,2) and data['n']==8160
        assert np.isclose(np.exp(x[:,0].mean()),data['ppl'])
        row={k:data[k] for k in ['ppl','acc','n']}
        if (src/(tag+'_counts.json')).exists():
            d=json.loads((src/(tag+'_counts.json')).read_text())
            row.update({k:v for k,v in d.items() if k!='matrices'})
            row['metadata_and_1d_bytes']=d['bytes']-sum(m[1] for m in d['matrices'])
            row['raw16_bytes']=2*d['params'];row['fraction']=d['bytes']/row['raw16_bytes']
            assert row['bpw']<= (4 if tag in ('fb','plain') else 2.5)
            if tag in tags and (src/(tag+'.e8')).exists():
                assert (src/(tag+'.e8')).stat().st_size==d['bytes']
                assert sha(src/(tag+'.e8'))==d['sha256']
        rows[tag]=row
    tags0=['bf16','fb','plain']
    pairs={}
    bs=np.random.default_rng(625).integers(0,8,(20000,8))
    def data(t):
        return np.array(json.loads((src/(t+'_test.json')).read_text())['samples'])
    for tag in tags:
        for alt in tags0:
            dif=data(tag)-data(alt)
            samples=dif.reshape(8,4,2).mean(axis=1)[bs].mean(axis=1)
            lo,hi=np.percentile(samples,[2.5,97.5],axis=0)
            pairs[tag+'_vs_'+alt]=dict(mean_nats_per_token=dif[:,0].mean(),ppl_ratio=np.exp(dif[:,0].mean()),
                ppl_ratio_ci95=np.exp([lo[0],hi[0]]).tolist(),accuracy_delta_pp=100*dif[:,1].mean(),accuracy_delta_ci95_pp=(np.array([lo[1],hi[1]])*100).tolist(),
                windows_with_lower_nll=int(np.sum(dif[:,0]<0)),nll_delta_per_window=dif[:,0].tolist(),
                accuracy_delta_per_window=dif[:,1].tolist())
        tags0.append(tag)
    obj=dict(models=rows,comparisons=pairs,
             test_sha256=sha(src/'test.npy') if (src/'test.npy').exists() else None,cal_sha256=sha(src/'cal.npy') if (src/'cal.npy').exists() else None,
             resampling='20k paired percentile draws, 8 consecutive nonoverlapping blocks of 4 windows, seed 625; exploratory only')
    Path('paired_s.json').write_text(json.dumps(obj,indent=2))
    print(rows)
    print({k:(v['ppl_ratio'],v['accuracy_delta_pp']) for k,v in pairs.items()})
if __name__=='__main__':compare(sys.argv[1:] or ['comp'])

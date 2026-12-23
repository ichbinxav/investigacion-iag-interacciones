import json
from pathlib import Path
import numpy as np

def models():
    rows={}
    original=json.loads(Path('../WL26/qwen/language.json').read_text())
    existing=json.loads(Path('../WL26/qwen/mix_language.json').read_text())
    for name,value in original.items():
        rows['WL26 '+name]=dict(loss=value['loss'],pred=value['pred'],labels=value['truth'])
    rows['WL26 archive']=dict(loss=existing['loss'][:144],pred=existing['pred'][:144],labels=existing['truth'][:144],bpw=existing['bpw'])
    for p in Path('.').glob('*-result.json'):
        for name,value in json.loads(p.read_text()).items():
            rows[name]=value|{k:value[k][96:] for k in ('loss','pred','labels')}
    return rows

def compare(rows):
    reference=rows.get('GPTQ-Int4',rows['WL26 bf16'])
    targets=np.array(reference['labels'])
    ref_loss=np.array(reference['loss'])
    ref_correct=np.array(reference['pred'])==targets
    rng=np.random.default_rng(27)
    # Resample six windows as clusters. The interval is descriptive.
    indices=rng.integers(6,size=(10000,6))
    result={}
    for name,value in rows.items():
        assert value['labels']==reference['labels']
        losses=np.array(value['loss'])
        correct=np.array(value['pred'])==targets
        delta=(losses-ref_loss).reshape(6,24).mean(1)
        ci=np.expm1(np.quantile(delta[indices].mean(1),[.025,.975]))
        res=dict(bpw=value.get('bpw'),ppl=float(np.exp(losses.mean())), correct=int(correct.sum()), gain=int((correct&~ref_correct).sum()),
            lost=int((ref_correct&~correct).sum()), paired_window_ci_relative=ci.tolist())
        result[name]=res
        print(name,res)
    Path('comparison.json').write_text(json.dumps({'reference':'GPTQ-Int4' if 'GPTQ-Int4' in rows else 'WL26 bf16','results':result},indent=2))

if __name__=='__main__':
    compare(models())

"""Export the 20 of 64 policy and re-evaluate the exact saved bytes on GPTQ."""
import json
from pathlib import Path
import numpy as np
from compare import labels,norm
from ranges import ModelRanges
from export_output import HEADER,MAGIC,WIDTH,ROWS,encode_block,decode_block,optimize
from scipy.special import logsumexp

def run():
    model=ModelRanges('BF16')
    model.root=model.root.parent/'export_hybrid'
    model.root.mkdir(exist_ok=True)
    normalizer=np.load('normalizer.npy')
    states={name:norm(np.load(name+'-27.npz')[name],normalizer) for name in ('GPTQ-Int4','AWQ')}
    power=np.mean(np.concatenate([s[:96] for s in states.values()])**2,axis=0)
    importance=np.ascontiguousarray(np.clip(power/max(np.median(power),1e-9),.02,200),'f')
    path=Path('/mnt/data/WL27_Qwen_GPTQ_Head.bin')
    tmp=path.with_suffix('.partial')
    with tmp.open('wb') as file:
        file.write(HEADER.pack(MAGIC,ROWS,WIDTH))
        for start,w in model.matrices('lm_head.weight'):
            low,ls=optimize(w,4,importance)
            high,hs=optimize(w,8,importance)
            gain=np.zeros(len(w))
            for x in states.values():
                teacher=x[:96]@w.T
                p=np.exp(teacher-teacher.max(1,keepdims=True))
                gain+=(p*(1-p/p.sum(1,keepdims=True))*((x[:96]@low.T-teacher)**2
                     -(x[:96]@high.T-teacher)**2)).mean(0)
            rank=np.argsort(np.argsort(-gain.reshape(-1,64),axis=1),axis=1)
            for i,mask in enumerate(rank<20):
                segment=slice(i*64,(i+1)*64)
                file.write(encode_block(mask,low[segment],ls[segment],high[segment],hs[segment]))
            print(start,flush=True)
    tmp.replace(path)
    x=states['GPTQ-Int4']
    den=np.full(len(labels),-np.inf)
    top=den.copy()
    pred=np.zeros(len(labels),int)
    target=np.zeros(len(labels))
    start=0
    with path.open('rb') as file:
        assert HEADER.unpack(file.read(HEADER.size))==(MAGIC,ROWS,WIDTH)
        while True:
            blocks=[]
            for _ in range(32):
                data=decode_block(file)
                if data is None:break
                blocks.append(data)
            if not blocks:break
            w=np.concatenate(blocks)
            z=x@w.T
            idx=(labels>=start)&(labels<start+len(w))
            den=np.logaddexp(den,logsumexp(z,axis=1))
            pred=np.where(z.max(1)>top,z.argmax(1)+start,pred)
            top=np.maximum(top,z.max(1))
            target[idx]=z[idx,labels[idx]-start]
            start+=len(w)
    assert start==ROWS
    nll=den-target
    ref=json.loads(Path('hybrid_opt.json').read_text())['GPTQ-Int4:20']
    np.testing.assert_array_equal(pred,ref['pred'])
    np.testing.assert_allclose(nll,ref['nll'],rtol=5e-6,atol=5e-6)
    result=dict(bytes=path.stat().st_size, head_bpw=path.stat().st_size*8/(ROWS*WIDTH),
                correct=int((pred[96:]==labels[96:]).sum()), hold_ppl=float(np.exp(nll[96:].mean())))
    Path('export_hybrid.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)
if __name__=='__main__':
    run()

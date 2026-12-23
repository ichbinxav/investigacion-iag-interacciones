"""Allocate the readout for official quantized bodies on calibration windows."""
from pathlib import Path
import json
import numpy as np
from scipy.special import logsumexp
from compare import PARENT, labels, norm
from output_opt import optimize
from ranges import ModelRanges

def run():
    model=ModelRanges('BF16')
    model.root=model.root.parent/'hybrid_opt'
    model.root.mkdir(exist_ok=True)
    normalizer=np.load('normalizer.npy')
    names=['GPTQ-Int4','AWQ']
    states={name:norm(np.load(name+'-27.npz')[name],normalizer) for name in names}
    power=np.mean(np.concatenate([s[:96] for s in states.values()])**2,axis=0)
    importance=np.ascontiguousarray(np.clip(power/max(np.median(power),1e-9),.02,200),'f')
    capacities=(0,8,12,16,20,24,32)
    policies=[(name,capacity) for name in names for capacity in (64,*capacities)]
    den={p:np.full(len(labels),-np.inf) for p in policies}
    top={p:v.copy() for p,v in den.items()}
    y={p:np.zeros(len(labels)) for p in policies}
    pred={p:np.zeros(len(labels),int) for p in policies}
    cost={}
    for start,w in model.matrices('lm_head.weight'):
        low=optimize(w,4,importance)
        high=optimize(w,8,importance)
        zs={name:(x@w.T,x@low.T,x@high.T) for name,x in states.items()}
        gain=np.zeros(len(w))
        for teacher,low_logits,high_logits in zs.values():
            t=teacher[:96]
            p=np.exp(t-t.max(1,keepdims=True))
            gain+=(p*(1-p/p.sum(1,keepdims=True))*((low_logits[:96]-t)**2-(high_logits[:96]-t)**2)).mean(0)
        order=np.argsort(np.argsort(-gain.reshape(-1,64),axis=1),axis=1).ravel()
        target=(labels>=start)&(labels<start+len(w))
        for key in policies:
            name,capacity=key
            teacher,zl,zh=zs[name]
            z=teacher if capacity==64 else np.where(order<capacity,zh,zl)
            den[key]=np.logaddexp(den[key],logsumexp(z,axis=1))
            pred[key]=np.where(z.max(1)>top[key],z.argmax(1)+start,pred[key])
            top[key]=np.maximum(top[key],z.max(1))
            y[key][target]=z[target,labels[target]-start]
        print(start,flush=True)
    out={}
    for key in policies:
        name,capacity=key
        loss=den[key]-y[key]
        wins=pred[key]==labels
        base=pred[(name,64)]==labels
        correct=int(wins[96:].sum())
        headbits=16 if capacity==64 else 4.125+capacity/16+(0 if capacity==0 else 1/3584)
        rate=json.loads(Path(name+'-result.json').read_text())[name]['bpw']
        rate-=(16-headbits)*152064*3584/7615616512
        k=name+':'+str(capacity)
        out[k]=dict(head_bpw=headbits,whole_bpw=rate,cal_ppl=float(np.exp(loss[:96].mean())),hold_ppl=float(np.exp(loss[96:].mean())),
                    correct=correct,lost=int((base&~wins)[96:].sum()),gains=int((wins&~base)[96:].sum()),
                    nll=loss.tolist(),pred=pred[key].tolist(),labels=labels.tolist())
        print(k,rate,out[k]['hold_ppl'],correct,out[k]['gains'],out[k]['lost'],flush=True)
    Path('hybrid_opt.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':
    run()

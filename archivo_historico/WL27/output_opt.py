"""Use calibration logits to allocate bits to output rows under equal storage."""
import json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
from compare import PARENT, calibration, labels, scalar, norm
from ranges import ModelRanges

import ctypes
kernel=ctypes.CDLL(str(Path(__file__).with_name('scalar_opt.so')))
kernel.round_weighted.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int]
def optimize(w, bits, importance):
    result=w.copy(order='C')
    kernel.round_weighted(result.ctypes.data,importance.ctypes.data,result.size//128,result.shape[1],bits)
    return result

def run():
    model=ModelRanges('BF16')
    model.root=model.root.parent/'output_opt'
    model.root.mkdir(exist_ok=True)
    name='model.norm.weight'
    jobs=model.chunks([name])
    model.download(jobs)
    x=norm(np.load(PARENT/'qwen/state27.npy')[0],
           model.as_float(name,model.tensor(name,jobs)))
    for job in jobs:
        model.path(job).unlink()
    policies=['BF16','fixed4','fixed5','fixed6','fixed7','fixed8','old4','old5','mix4-6-simple','mix4-6-KL','mix4-6-count','mix4-8-KL']
    den={p:np.full(len(labels),-np.inf) for p in policies}
    top={p:v.copy() for p,v in den.items()}
    y={p:np.zeros(len(labels)) for p in policies}
    pred={p:np.zeros(len(labels),int) for p in policies}
    policy_bits=dict(zip(policies,[16,4.125,5.125,6.125,7.125,8.125,4.125,5.125]+[5.125+1/3584]*4))
    importance=np.mean(x[:calibration]**2,axis=0)
    importance=np.ascontiguousarray(np.clip(importance/max(np.median(importance),1e-9),.02,200),'f')
    for start,w in model.matrices('lm_head.weight'):
        t=x@w.T
        z={bits:x@optimize(w,bits,importance).T for bits in (4,5,6,7,8)}
        result={'BF16':t}|{f'fixed{bits}':z[bits] for bits in z}
        result.update({f'old{bits}':x@scalar(w,bits).T for bits in (4,5)})
        cal=t[:calibration]
        probability=np.exp(cal-cal.max(1,keepdims=True))
        err4=(z[4][:calibration]-cal)**2
        for policy in policies[8:]:
            high=8 if '4-8' in policy else 6
            capacity=16 if high==8 else 32
            if policy.endswith('simple'):
                gain=(err4-(z[high][:calibration]-cal)**2).mean(0)
            elif policy.endswith('count'):
                gain=probability.mean(0)
            else:
                gain=(probability*(1-probability/probability.sum(1,keepdims=True))*
                    (err4-(z[high][:calibration]-cal)**2)).mean(0)
            assert len(gain)%64==0
            rank=np.argsort(gain.reshape(-1,64),axis=1)[:,-capacity:]
            preserve=np.zeros((len(gain)//64,64),bool)
            np.put_along_axis(preserve,rank,True,axis=1)
            result[policy]=np.where(preserve.ravel(),z[high],z[4])
        target=(labels>=start)&(labels<start+len(w))
        for p,logits in result.items():
            den[p]=np.logaddexp(den[p],logsumexp(logits,axis=1))
            largest=logits.max(1)
            pred[p]=np.where(largest>top[p],logits.argmax(1)+start,pred[p])
            top[p]=np.maximum(top[p],largest)
            y[p][target]=logits[target,labels[target]-start]
        print(start,flush=True)
    out={}
    base=pred['BF16']==labels
    for p in policies:
        loss=den[p]-y[p]
        wins=pred[p]==labels
        end=slice(calibration,None)
        out[p]=dict(head_bpw=policy_bits[p],whole_model_bpw=16-(16-policy_bits[p])*152064*3584/7615616512,
                    cal_ppl=float(np.exp(loss[:calibration].mean())),hold_ppl=float(np.exp(loss[end].mean())),
                    correct=int(wins[end].sum()),gains=int((wins&~base)[end].sum()),losses=int((~wins&base)[end].sum()),
                    nll=loss.tolist(),pred=pred[p].tolist(),labels=labels.tolist())
        print(p, {k:v for k,v in out[p].items() if k not in ('nll','pred','labels')}, flush=True)
    Path('output_opt.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':
    run()

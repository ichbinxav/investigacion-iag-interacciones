"""Choose output precision from calibration tokens using the final model distribution."""
import json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
from compare import PARENT, calibration, labels, scalar, norm
from ranges import ModelRanges

def run():
    model=ModelRanges('BF16')
    model.root=model.root.parent/'head_evaluation'
    model.root.mkdir(exist_ok=True)
    names=['BF16','scalar4','mix','coupled']
    raw=np.load(PARENT/'qwen/state27.npy')
    final=Path('BF16-27.npz')
    reps={k:raw[i] for i,k in enumerate(names)}
    reps['WL26'] = np.load('archive_final.npy').reshape(21,24,3584)[:6].reshape(-1,3584)
    reps['WL26'] = np.vstack([raw[0,:calibration],reps['WL26']])
    if final.exists():
        with np.load(final) as data:
            reps.update({k:data[k] for k in ('e8','protect-5')})
    for competitor in ('GPTQ-Int4','AWQ'):
        checkpoint=Path(competitor+'-27.npz')
        if checkpoint.exists():
            with np.load(checkpoint) as records:
                reps[competitor]=records[competitor]
    key='model.norm.weight'
    jobs=model.chunks([key])
    model.download(jobs)
    weight=model.as_float(key,model.tensor(key,jobs))
    for job in jobs:
        model.path(job).unlink()
    states={k:norm(v,weight) for k,v in reps.items()}
    options=[(k,b) for k in reps for b in (3,4,5,16)]
    partitions={option:np.full(len(labels),-np.inf) for option in options}
    maxima={option:value.copy() for option,value in partitions.items()}
    targets={option:np.zeros(len(labels)) for option in options}
    predictions={option:np.zeros(len(labels),int) for option in options}
    teacher_logsum=np.full(calibration,-np.inf)
    teacher_averages={option:np.zeros(calibration) for option in options}
    for start,w in model.matrices('lm_head.weight'):
        weights={b:(w if b==16 else scalar(w,b)) for b in (3,4,5,16)}
        teacher=states['BF16'][:calibration]@w.T
        updated=np.logaddexp(teacher_logsum,logsumexp(teacher,axis=1))
        mass=np.exp(teacher-updated[:,None])
        old_mass=np.exp(teacher_logsum-updated)
        seen=(labels>=start)&(labels<start+len(w))
        for option in options:
            k,b=option
            z=states[k]@weights[b].T
            delta=teacher-z[:calibration]
            teacher_averages[option]=old_mass*teacher_averages[option]+(mass*delta).sum(1)
            partitions[option]=np.logaddexp(partitions[option],logsumexp(z,axis=1))
            predictions[option]=np.where(z.max(1)>maxima[option],z.argmax(1)+start,predictions[option])
            maxima[option]=np.maximum(maxima[option],z.max(1))
            targets[option][seen]=z[seen,labels[seen]-start]
        teacher_logsum=updated
        print(start,flush=True)
    report={}
    for k,b in options:
        option=k,b
        loss=partitions[option]-targets[option]
        kl=partitions[option][:calibration]-teacher_logsum+teacher_averages[option]
        report[k+':'+str(b)]=dict(cal_kl=float(kl.mean()),cal_nll=float(loss[:calibration].mean()),
             hold_nll=float(loss[calibration:].mean()),hold_ppl=float(np.exp(loss[calibration:].mean())),
             hold_correct=int((predictions[option][calibration:]==labels[calibration:]).sum()))
    assert abs(report['BF16:16']['cal_kl'])<1e-5
    Path('lexical.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    run()

"""Equivalent E8 variants with one encoding shared across the two paths."""
import compare as original
from compare import *

def run_layer_shared(model,jobs,layer,states,byte_counts):
    prefix=f'model.layers.{layer}.'
    traces={}
    raw=lambda name: model.as_float(prefix+name,model.tensor(prefix+name,jobs))
    def linear(role,inputs):
        w=raw(role+'.weight')
        b=raw(role+'.bias') if prefix+role+'.bias' in model.entries else 0
        out={'BF16':inputs['BF16']@w.T+b,
             'scalar4':inputs['scalar4']@scalar(w,4).T+b}
        q,size=encode_e8(w,inputs['e8'],2.8,False)
        out['e8']=inputs['e8']@q.T+b
        byte_counts['e8']+=size
        x=inputs['protect-5']
        if layer in (0,1,3,26,27):
            out['protect-5']=x@scalar(w,5).T+b
            byte_counts['protect-5']+=w.size*5.125/8
            return out
        result=x@q.T
        del q
        if role in ('self_attn.q_proj','self_attn.v_proj','mlp.down_proj'):
            q2,size2=encode_e8(w,x,2.8,True)
            weighted=x@q2.T
            target=x[:calibration]@w.T
            if np.mean((weighted[:calibration]-target)**2)<np.mean((result[:calibration]-target)**2):
                result,size=weighted,size2
                traces['protect-5.'+role]='weighted'
            else:
                traces['protect-5.'+role]='E8'
        out['protect-5']=result+b
        byte_counts['protect-5']+=size
        return out
    def add(x,y):
        return {key:x[key]+y[key] for key in x}
    normalizer=raw('input_layernorm.weight')
    z={key:norm(x,normalizer) for key,x in states.items()}
    q,k,v=(linear(role,z) for role in ROLES[:3])
    z={mode:attention(q[mode],k[mode],v[mode]) for mode in states}
    states=add(states,linear(ROLES[3],z))
    normalizer=raw('post_attention_layernorm.weight')
    z={key:norm(x,normalizer) for key,x in states.items()}
    g,u=linear(ROLES[4],z),linear(ROLES[5],z)
    return add(states,linear(ROLES[6],{m:g[m]*expit(g[m])*u[m] for m in states})),traces

def run():
    model=ModelRanges('BF16')
    modes=['BF16','scalar4','e8','protect-5']
    counts={mode:0 for mode in modes}
    states=None
    for layer in range(27,-1,-1):
        save=data_path('BF16',layer)
        if save.exists():
            with np.load(save) as stored:
                states={m:stored[m] for m in modes}
                counts=json.loads(str(stored['counts']))
            break
    else:
        layer=-1
    if states is None:
        states=initial(model,modes)
    def jobs_at(block):
        return model.chunks([key for key in model.entries if key.startswith(f'model.layers.{block}.')])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(1) as prefetch:
        pending=None
        for layer in range(layer+1,28):
            jobs=jobs_at(layer)
            if pending is None:
                model.download(jobs)
            else:
                pending.result()
            pending=prefetch.submit(model.download,jobs_at(layer+1)) if layer<27 else None
            states,traces=run_layer_shared(model,jobs,layer,states,counts)
            assert all(np.isfinite(v).all() for v in states.values())
            path=data_path('BF16',layer)
            tmp=path.with_suffix('.tmp.npz')
            np.savez(tmp,**states,counts=json.dumps(counts),traces=json.dumps(traces))
            tmp.replace(path)
            for job in jobs:
                model.path(job).unlink(missing_ok=True)
            print('BF16',layer,counts,flush=True)
    evaluate(model,states,counts)

if __name__=='__main__':
    run()

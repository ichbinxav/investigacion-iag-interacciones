import sys
import json
import ctypes
from pathlib import Path
import numpy as np
from scipy.special import softmax, expit, logsumexp
from ranges import ModelRanges

WORK = Path(__file__).resolve().parent
PARENT = WORK.parent / 'WL26'
sys.path.insert(0,str(PARENT))
import e8
import lattice
lib = ctypes.CDLL(str(PARENT/'qwen/fast.so'))
trellis_lib=ctypes.CDLL(str(PARENT/'qwen/libwl22.so'))
trellis_lib.encode22.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
lib.round26.argtypes = [ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
sequence = np.load(PARENT/'qwen/fair20.npz')['seq']
ids = sequence[np.r_[0:4,20:26]]
batch, steps = ids.shape[0], ids.shape[1]-1
labels = ids[:,1:].ravel()
calibration = 4*steps
positions = np.arange(steps)[:,None] * 1e6**(-np.arange(64)/64)
angle = np.tile(positions,(1,2)).astype('f')
cos, sin = np.cos(angle),np.sin(angle)
triangle = np.triu_indices(steps,1)
packed_root = Path('/tmp/wl26q')
part_bytes = 3056
ROLES=('self_attn.q_proj','self_attn.k_proj','self_attn.v_proj','self_attn.o_proj','mlp.gate_proj','mlp.up_proj','mlp.down_proj')

def norm(x,w):
    return x/np.sqrt((x*x).mean(-1,keepdims=True)+1e-6)*w

def attention(q,k,v):
    def split(t):
        return t.reshape(batch,steps,-1,128).transpose(0,2,1,3)
    def rotate(t):
        return t*cos+np.concatenate([-t[...,64:],t[...,:64]],axis=-1)*sin
    q,k,v = (split(t) for t in (q,k,v))
    scores = rotate(q)@rotate(k).repeat(7,axis=1).swapaxes(-1,-2) / np.float32(np.sqrt(128))
    scores[:,:,triangle[0],triangle[1]]=-np.inf
    return (softmax(scores,axis=-1)@v.repeat(7,axis=1)).transpose(0,2,1,3).reshape(-1,3584)

def scalar(w, bits):
    out = w.copy(order='C')
    lib.round26(out.ctypes.data,out.size//128,bits)
    return out

def trellis(w, bits=3):
    from scipy.special import ndtri
    out=np.empty_like(w)
    w=np.ascontiguousarray(w)
    packed=np.empty((w.size//128,16*bits+2),dtype='u1')
    signs=np.random.default_rng(19).choice([-1,1],128).astype('f')
    levels=(ndtri((np.arange(2<<bits)+.5)/(2<<bits))*1.35).astype('f')
    trellis_lib.encode22(w.ctypes.data,out.ctypes.data,w.size,bits,signs.ctypes.data,
                         levels.ctypes.data,packed.ctypes.data,1,1)
    return out,packed.nbytes

def decode_quant(model, jobs, key):
    raw = lambda suffix: model.tensor(key+'.'+suffix,jobs)
    scales = raw('scales').astype('f')
    zero_words = raw('qzeros').view('u4')
    words = raw('qweight').view('u4')
    shifts=np.arange(0,32,4,dtype='u4')
    if model.variant=='AWQ':
        shifts=shifts[[0,4,1,5,2,6,3,7]]
    zeros = ((zero_words[...,None]>>shifts)&15).reshape(len(scales),-1).astype('f')
    if model.variant=='GPTQ-Int4':
        zeros+=1
        g=raw('g_idx')
        input_size=8*words.shape[0]
    else:
        input_size=words.shape[0]
        g=np.arange(input_size)//128
    output=np.empty((scales.shape[1],input_size),'f')
    for start in range(0,len(output),512):
        end=min(start+512,len(output))
        if model.variant=='GPTQ-Int4':
            packed=words[:,start:end]
            q=((packed[:,None,:]>>shifts[None,:,None])&15).reshape(input_size,end-start)
        else:
            packed=words[:,start//8:end//8]
            q=((packed[...,None]>>shifts)&15).reshape(input_size,end-start)
        q=q.astype('f')
        q-=zeros[:,start:end][g]
        q*=scales[:,start:end][g]
        output[start:end]=q.T
    return output

def encode_e8(w,x,bits,diag):
    # The entire serialized width includes all column and row scales.
    if diag:
        power = np.sqrt((x[:calibration]**2).mean(0))
        scale = np.clip(power/max(np.median(power),1.e-7),.12,8).astype('<f2').astype('f')
    else:
        scale = np.ones(w.shape[1],'f')
    out = np.empty_like(w)
    total = 0
    for start in range(0,len(w),1024):
        rows=w[start:start+1024]
        budget = int(rows.size*bits/8)-scale.size*2
        blob,_=e8.matrix(rows*scale,None,budget)
        total+=len(blob)+scale.size*2
        out[start:start+len(rows)]=e8.recover(blob,rows.shape)/scale
    return out,total

def best_linear(w,x,budget,diag):
    if not diag:
        q,size = encode_e8(w,x,budget,False)
        return x@q.T,size,'E8'
    # Fit the allocation on the calibration windows only.
    learn=x[:calibration]
    target=learn@w.T
    results=[]
    for weighted in (False,True):
        q,size=encode_e8(w,x,budget,weighted)
        error=float(np.mean((learn@q.T-target)**2))
        results.append((error,x@q.T,size,'weighted' if weighted else 'E8'))
    _,out,size,method=min(results,key=lambda t:t[0])
    return out,size,method

def data_path(mode,layer):
    return Path(f'{mode}-{layer:02d}.npz')

def run_layer(model,jobs,layer,states,byte_counts):
    prefix=f'model.layers.{layer}.'
    traces={}
    raw=lambda name: model.as_float(prefix+name,model.tensor(prefix+name,jobs))
    def linear(role, inputs):
        name=prefix+role+'.weight'
        competitor = model.variant != 'BF16'
        w=decode_quant(model,jobs,prefix+role) if competitor else raw(role+'.weight')
        b=raw(role+'.bias') if prefix+role+'.bias' in model.entries else 0
        out={}
        for mode,x in inputs.items():
            if mode in ('BF16','GPTQ-Int4','AWQ'):
                out[mode]=x@w.T+b
            elif mode=='scalar4':
                out[mode]=x@scalar(w,4).T+b
            elif mode=='trellis3':
                quantized,size=trellis(w)
                out[mode]=x@quantized.T+b
                byte_counts[mode]+=size
                del quantized
            elif mode.startswith('protect-') and (layer in (0,1,3,26,27)):
                out[mode]=x@scalar(w,5).T+b
                byte_counts[mode]+=w.size*5.125/8
            else:
                budget=2.8
                result,size,method=best_linear(w,x,budget,mode.startswith('protect-') and role in ('self_attn.q_proj','self_attn.v_proj','mlp.down_proj'))
                out[mode]=result+b
                byte_counts[mode]+=size
                traces[mode+'.'+role]=method
        return out
    def add(x,y):
        return {k:x[k]+y[k] for k in x}
    z = {k:norm(x,raw('input_layernorm.weight')) for k,x in states.items()}
    q,k,v=(linear(role,z) for role in ROLES[:3])
    z={m:attention(q[m],k[m],v[m]) for m in states}
    states=add(states,linear(ROLES[3],z))
    z={k:norm(x,raw('post_attention_layernorm.weight')) for k,x in states.items()}
    g,u=linear(ROLES[4],z),linear(ROLES[5],z)
    states=add(states,linear(ROLES[6],{m:g[m]*expit(g[m])*u[m] for m in states}))
    return states,traces

def initial(model,modes):
    x=np.empty((len(labels),3584),'f')
    inputs=ids[:,:-1].ravel()
    if model.variant=='BF16':
        x=np.load(PARENT/'qwen/inputs.npy').reshape(41,24,3584)[np.r_[0:4,20:26]].reshape(-1,3584)
        return {m:x.copy() if m=='BF16' else scalar(x,4 if m in ('scalar4','protect-5') else 3) for m in modes}
    for start,w in model.matrices('model.embed_tokens.weight'):
        keep=(inputs>=start)&(inputs<start+len(w))
        x[keep]=w[inputs[keep]-start]
        if start>inputs.max():
            break
    return {m:x.copy() for m in modes}

def evaluate(model, states, counts):
    norm_key='model.norm.weight'
    jobs=model.chunks([norm_key])
    model.download(jobs)
    normalizer=model.as_float(norm_key,model.tensor(norm_key,jobs))
    for job in jobs:
        model.path(job).unlink()
    scores={m:np.full(len(labels),-np.inf) for m in states}
    den={m:v.copy() for m,v in scores.items()}
    predictions={m:np.zeros(len(labels),int) for m in states}
    y={m:np.zeros(len(labels)) for m in states}
    x={m:norm(v,normalizer) for m,v in states.items()}
    for start,w in model.matrices('lm_head.weight'):
        sel=(labels>=start)&(labels<start+len(w))
        for mode in states:
            weight=w
            if mode=='scalar4' or mode.startswith('protect-'):
                weight=scalar(w,4)
            elif mode.startswith('e8') or mode=='trellis3':
                weight=scalar(w,3)
            z=x[mode]@weight.T
            maximum=z.max(1)
            predictions[mode]=np.where(maximum>scores[mode],z.argmax(1)+start,predictions[mode])
            scores[mode]=np.maximum(scores[mode],maximum)
            den[mode]=np.logaddexp(den[mode],logsumexp(z,axis=1))
            y[mode][sel]=z[sel,labels[sel]-start]
    report={}
    for mode in states:
        indices=slice(calibration,None)
        loss=den[mode]-y[mode]
        pred=predictions[mode]
        elements=sum(int(np.prod(t[3])) for t in model.entries.values())
        if mode in ('AWQ','GPTQ-Int4'):
            bits=sum(int(np.prod(t[3]))*np.dtype({'I32':'i4','F16':'f2','BF16':'u2','F32':'f4'}[t[4]]).itemsize*8 for t in model.entries.values())/7615616512
        elif mode=='BF16':
            bits=16
        elif mode=='scalar4':
            bits=4.1255
        else:
            body=sum(int(np.prod(t[3])) for key,t in model.entries.items() if key.startswith('model.layers.') and len(t[3])==2)
            vocab=2*152064*3584
            bits=(counts[mode]*8+vocab*((4 if mode.startswith('protect-') else 3)+.125)+(elements-body-vocab)*16)/elements
        report[mode]={'bpw':bits,'ppl':float(np.exp(loss[indices].mean())),'correct':int((pred[indices]==labels[indices]).sum()),'loss':loss.tolist(),'pred':pred.tolist(),'labels':labels.tolist()}
        print(mode, report[mode]['bpw'],report[mode]['ppl'],report[mode]['correct'],flush=True)
    Path(model.variant+'-result.json').write_text(json.dumps(report))

def run(variant):
    model=ModelRanges(variant)
    modes=['BF16','scalar4','e8','protect-5','trellis3'] if variant=='BF16' else [variant]
    counts={mode:0 for mode in modes}
    states=None
    for layer in range(27,-1,-1):
        save=data_path(variant,layer)
        if save.exists():
            stored=np.load(save)
            states={m:stored[m] for m in modes}
            counts=json.loads(str(stored['counts']))
            break
    else:
        layer=-1
    if states is None:
        states=initial(model,modes)
    for layer in range(layer+1,28):
        keys=[key for key in model.entries if key.startswith(f'model.layers.{layer}.')]
        jobs=model.chunks(keys)
        model.download(jobs)
        states,traces=run_layer(model,jobs,layer,states,counts)
        assert all(np.isfinite(state).all() for state in states.values())
        path=data_path(variant,layer)
        tmp=path.with_suffix('.tmp.npz')
        np.savez(tmp,**states,counts=json.dumps(counts),traces=json.dumps(traces))
        tmp.replace(path)
        for job in jobs:
            model.path(job).unlink(missing_ok=True)
        print(variant,layer,counts,flush=True)
    evaluate(model,states,counts)

if __name__=='__main__':
    run(sys.argv[1])

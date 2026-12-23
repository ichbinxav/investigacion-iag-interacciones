"""Full, untied Qwen2.5 7B Instruct GPTQ reference. No calibration or tuning."""
import sys, time, resource
import numpy as np
from scipy.special import expit
from scipy.special import logsumexp
from data import HERE, CFG, D, V, M, L, params, sizes, parts, tensors, samples, scratch, wait, layer_parts
from decode import dequant, check_rows, selftest
sys.path.insert(0,str(HERE.parent))
from model import attention,norm

def load(name):
    i,a,b,shape,dt=tensors[name]
    piece=f'L{name.split(".")[2]}_{i}' if dt=='<u4' else f'small{i}'
    j,base,limit=parts[piece]
    assert i==j and base<=a<b<=limit
    return np.memmap(wait(piece),dt,'r',offset=a-base,shape=shape)

def embed(ids):
    idx=ids[:,:-1].ravel()
    x=np.full((len(idx),D),np.nan,dtype='f')
    for j in np.unique(idx//8192):
        sel=idx//8192==j
        path=wait(f'E{j}')
        data=np.memmap(path,'<f2','r').reshape(-1,D)
        x[sel]=data[idx[sel]%8192]
        del data
    assert np.isfinite(x).all()
    return x

def block(x,l,rows,T):
    prefix=f'model.layers.{l}.'
    eps=CFG['rms_norm_eps']
    checked=0
    def weights(name,lo=0,hi=None):
        nonlocal checked
        key=prefix+name+'_proj.'
        q,z,s,g=(load(key+suffix) for suffix in ('qweight','qzeros','scales','g_idx'))
        if hi is not None:
            assert lo%8==hi%8==0
            q=q[:,lo:hi]
            z=z[:,lo//8:hi//8]
            s=s[:,lo:hi]
        W=dequant(q,z,s,g)
        checked+=check_rows(W,q,z,s,g)
        return W
    def proj(name,a):
        key=prefix+'self_attn.'+name+'_proj.bias'
        v=a@weights('self_attn.'+name)
        if key in tensors:v+=load(key).astype('f')
        return v
    w=norm(x,load(prefix+'input_layernorm.weight').astype('f'),eps)
    q,k,v=[proj(j,w) for j in 'qkv']
    del w
    y=attention(q,k,v,CFG,rows,T)
    del q,k,v
    x+=proj('o',y)
    del y
    w=norm(x,load(prefix+'post_attention_layernorm.weight').astype('f'),eps)
    # Keep each reduction over the entire input dimension, as in WL10.
    hidden=np.empty((len(x),M),'f')
    for a in range(0,M,1280):
        b=min(a+1280,M)
        gate=w@weights('mlp.gate',a,b)
        gate*=expit(gate)
        gate*=w@weights('mlp.up',a,b)
        hidden[:,a:b]=gate
        del gate
    del w
    for a in range(0,D,512):
        b=min(a+512,D)
        x[:,a:b]+=hidden@weights('mlp.down',a,b)
    del hidden
    assert x.dtype==np.float32 and np.isfinite(x).all()
    assert checked==6525288448//64//28
    return checked

def head():
    for j in range((V+8191)//8192):
        arr=np.memmap(wait(f'H{j}'),'<f2','r').reshape(-1,D)
        for k in range(0,len(arr),2048):
            yield j*8192+k,arr[k:k+2048].astype('f')
        del arr
        (scratch()/f'H{j}').unlink(missing_ok=True)
        (scratch()/f'usedH{j}').touch()

def scores(x,labels,blocks,vocab):
    mx=np.full(len(labels),-np.inf,'d')
    pred=np.full(len(labels),-1,'i')
    target=np.full(len(labels),np.nan,'d')
    den=np.zeros(len(labels),'d')
    seen=0
    for start,W in blocks:
        assert start==seen
        z=x@W.T
        assert np.isfinite(z).all() and z.dtype==np.float32
        sel=np.flatnonzero((labels>=start)&(labels<start+len(W)))
        target[sel]=z[sel,labels[sel]-start]
        arg=z.argmax(1)
        here=z[np.arange(len(z)),arg]
        pred=np.where(here>mx,start+arg,pred)
        newmx=np.maximum(mx,here)
        z-=newmx.astype('f')[:,None]
        np.exp(z,out=z)
        den*=np.exp(mx-newmx)
        den+=z.sum(axis=1,dtype='d')
        mx=newmx
        seen+=len(W)
        del z,W
    assert seen==vocab and np.isfinite(target).all()
    return dict(loss=mx+np.log(den)-target,pred=pred,acc=pred==labels,conf=1/den,labels=labels)

def score_test():
    rng=np.random.default_rng(42)
    x=rng.standard_normal((75,24),dtype='f')
    w=rng.standard_normal((300,24),dtype='f')
    labels=rng.integers(len(w),size=len(x))
    result=scores(x,labels,[(a,w[a:a+40]) for a in range(0,len(w),40)],len(w))
    z=(x@w.T).astype('d')
    ref=logsumexp(z,axis=1)-z[np.arange(len(x)),labels]
    err=np.max(abs(ref-result['loss']))
    assert err<1e-5 and (result['pred']==z.argmax(1)).all()
    print('Synthetic logits OK, max absolute NLL error',err,flush=True)

def checkpoint(root,i,x):
    tmp=root/'new.npy'
    np.save(tmp,x)
    tmp.replace(root/f'state{i}.npy')
    (root/f'state{i-1}.npy').unlink(missing_ok=True)
    if i>=0:
        for name,_ in layer_parts(i):(root/name).unlink(missing_ok=True)
        (root/f'done{i}').touch()

def run():
    start=time.monotonic()
    ids=samples()
    root=scratch()
    print('Parameters',params,'bytes',sum(sizes.values()),flush=True)
    saved=[l for l in range(-1,L) if (root/f'state{l}.npy').is_file()]
    if saved:
        index=max(saved)
        x=np.load(root/f'state{index}.npy')
    else:
        index=-1
        x=embed(ids)
        checkpoint(root,index,x)
    for piece in parts:
        if piece.startswith('E'):(root/piece).unlink(missing_ok=True)
    (root/'done-1').touch()
    for l in range(index+1,L):
        for part,_ in layer_parts(l):wait(part)
        lap=time.monotonic()
        checked=block(x,l,len(ids),ids.shape[1]-1)
        checkpoint(root,l,x)
        print(f'{l:2}  {time.monotonic()-lap:.2f}s  elapsed={time.monotonic()-start:.1f}s  std={x.std():.6g}  checked={checked}  peakKiB={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}',flush=True)
    x=norm(x,load('model.norm.weight').astype('f'),CFG['rms_norm_eps'])
    stats=scores(x,ids[:,1:].ravel(),head(),V)
    for i,tag in enumerate(('main','extra')):
        r=slice(i*1024,(i+1)*1024)
        scoreset={key:(val[r] if key=='labels' else val[None,r]) for key,val in stats.items()}
        np.savez(HERE/f'score_{tag}.npz',names=['nominal'],ids=ids[i*8:i*8+8],**scoreset)
        print(tag,'PPL',np.exp(scoreset['loss'].mean()),'hits',scoreset['acc'].sum(),flush=True)
    print('seconds',round(time.monotonic()-start,1),'peakKiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)

if __name__=='__main__':
    selftest()
    score_test()
    if '--test' not in sys.argv:run()

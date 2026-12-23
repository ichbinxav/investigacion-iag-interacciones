"""Pack the 4/8-bit readout and evaluate the actual decoded bytes."""
import ctypes
import struct
import json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
from compare import PARENT, calibration, labels, norm
from ranges import ModelRanges

LIB=ctypes.CDLL(str(Path(__file__).with_name('scalar_export.so')))
LIB.round_weighted.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_void_p]
WIDTH=3584
ROWS=152064
HEADER=struct.Struct('<8sII')
MAGIC=b'WL27OUT1'

def optimize(w,bits,importance):
    values=w.copy(order='C')
    scales=np.empty((len(w),WIDTH//128),dtype='<f2')
    LIB.round_weighted(values.ctypes.data,importance.ctypes.data,values.size//128,WIDTH,bits,scales.ctypes.data)
    return values,scales

def encode_block(high,low,low_scale,upper,upper_scale):
    buf=bytearray(np.packbits(high,bitorder='little'))
    for i,protected in enumerate(high):
        values,scale,bits=(upper[i],upper_scale[i],8) if protected else (low[i],low_scale[i],4)
        scale=scale.astype('<f2')
        codes=np.rint(values.reshape(-1,128)/scale.astype('f')[:,None]+((1<<bits)-1)*.5).astype('u1').ravel()
        assert codes.max()<(1<<bits)
        buf.extend(scale.tobytes())
        buf.extend(codes.tobytes() if protected else (codes[::2]+16*codes[1::2]).tobytes())
    return bytes(buf)

def decode_block(file):
    header=file.read(8)
    if not header:
        return None
    high=np.unpackbits(np.frombuffer(header,'u1'),bitorder='little').astype(bool)
    assert high.sum() in (16,20)
    weights=np.empty((64,WIDTH),'f')
    for i,protected in enumerate(high):
        scales=np.frombuffer(file.read(WIDTH//64),'<f2').astype('f')
        symbols=np.frombuffer(file.read(WIDTH if protected else WIDTH//2),'u1')
        if not protected:
            symbols=np.stack([symbols&15,symbols>>4],axis=1).ravel()
        weights[i]=((symbols.astype('f').reshape(-1,128)-(127.5 if protected else 7.5))*scales[:,None]).ravel()
    return weights

def run():
    model=ModelRanges('BF16')
    model.root=model.root.parent/'export_output'
    model.root.mkdir(exist_ok=True)
    name='model.norm.weight'
    jobs=model.chunks([name])
    model.download(jobs)
    normalizer=model.as_float(name,model.tensor(name,jobs))
    np.save('normalizer.npy',normalizer)
    x=norm(np.load(PARENT/'qwen/state27.npy')[0],normalizer)
    for job in jobs:
        model.path(job).unlink()
    importance=np.mean(x[:calibration]**2,axis=0)
    importance=np.ascontiguousarray(np.clip(importance/max(np.median(importance),1e-9),.02,200),'f')
    destination=Path('/mnt/data/WL27_Qwen_Head_5bit.bin')
    tmp=destination.with_suffix('.partial')
    with tmp.open('wb') as file:
        file.write(HEADER.pack(MAGIC,ROWS,WIDTH))
        for start,w in model.matrices('lm_head.weight'):
            low,ls=optimize(w,4,importance)
            upper,us=optimize(w,8,importance)
            teacher=x[:calibration]@w.T
            p=np.exp(teacher-teacher.max(1,keepdims=True))
            gain=(p*(1-p/p.sum(1,keepdims=True))*((x[:calibration]@low.T-teacher)**2
                   -(x[:calibration]@upper.T-teacher)**2)).mean(0)
            rank=np.argsort(gain.reshape(-1,64),axis=1)[:,-16:]
            preserve=np.zeros((len(gain)//64,64),bool)
            np.put_along_axis(preserve,rank,True,axis=1)
            for i,mask in enumerate(preserve):
                sl=slice(64*i,64*(i+1))
                file.write(encode_block(mask,low[sl],ls[sl],upper[sl],us[sl]))
            print(start,flush=True)
    tmp.replace(destination)

    den=np.full(len(labels),-np.inf)
    top=den.copy()
    pred=np.zeros(len(labels),int)
    target=np.zeros(len(labels))
    start=0
    with destination.open('rb') as file:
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
    ref=json.loads(Path('output_opt.json').read_text())['mix4-8-KL']
    np.testing.assert_array_equal(pred,ref['pred'])
    np.testing.assert_allclose(nll,ref['nll'],rtol=5e-6,atol=5e-6)
    result=dict(bytes=destination.stat().st_size, head_bpw=destination.stat().st_size*8/(ROWS*WIDTH),
                correct=int((pred[96:]==labels[96:]).sum()), hold_ppl=float(np.exp(nll[96:].mean())))
    Path('export_output.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)

if __name__=='__main__':
    run()

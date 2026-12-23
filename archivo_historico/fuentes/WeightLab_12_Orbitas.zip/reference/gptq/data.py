"""Public Qwen2.5 GPTQ-Int4 retrieval. All intervals are [start, stop)."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, json, os, subprocess, time
import numpy as np

HERE=Path(__file__).resolve().parent
REV='e9c932ac1893a49ae0fc497ad6e1e86e2e39af20'
BASE='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/'+REV
CFG=json.loads((HERE/'config.json').read_text())
D,M,V,L=(CFG[k] for k in ('hidden_size','intermediate_size','vocab_size','num_hidden_layers'))
assert (D,M,V,L)==(3584,18944,152064,28) and CFG['tie_word_embeddings'] is False
qc=CFG['quantization_config']
assert (qc['quant_method'],qc['bits'],qc['group_size'],qc['sym'],qc['desc_act'])==('gptq',4,128,True,False)
sizes={1:3999234216,2:1576146928}
tables=['model.embed_tokens.weight','lm_head.weight']
tensors={}
for i in sizes:
    header=(HERE/f'g{i}').read_bytes()
    base=8+int.from_bytes(header[:8],'little')
    assert base==len(header)
    end=base
    for name,val in json.loads(header[8:]).items():
        if name=='__metadata__':continue
        shape=tuple(val['shape'])
        dtype={'I32':'<u4','F16':'<f2'}[val['dtype']]
        a,b=[k+base for k in val['data_offsets']]
        assert name not in tensors and a==end and b-a==np.prod(shape)*np.dtype(dtype).itemsize
        end=b
        tensors[name]=(i,a,b,shape,dtype)
    assert end==sizes[i]
assert len(tensors)==L*33+3
params=sum(int(np.prod(shape))*(8 if k.endswith('qweight') else 1)
           for k,(_,a,b,shape,_) in tensors.items() if not k.endswith(('g_idx','qzeros','scales')))
assert params==7615616512

def samples():
    ids=np.vstack([np.load(HERE.parent/(name+'.npy'))[:8] for name in ('test7','extra')])
    assert ids.shape==(16,129)
    return ids

def layer_parts(j):
    keys=[v for k,v in tensors.items() if k.startswith(f'model.layers.{j}.') and v[4]=='<u4']
    assert len(keys)==21
    for i in sizes:
        bins=sorted((a,b) for p,a,b,_,_ in keys if p==i)
        if not bins:continue
        assert bins[-1][1]-bins[0][0]==sum(b-a for a,b in bins)
        yield f'L{j}_{i}',(i,bins[0][0],bins[-1][1])

def intervals():
    for i,table in enumerate(tables,1):
        assert tensors[table][0]==i
        yield f'small{i}',(i,tensors[table][2],sizes[i])
    for name,table in zip(('E','H'),tables):
        i,a,b,shape,_=tensors[table]
        assert shape==(V,D)
        ids=samples()[:,:-1].ravel()
        for row in range(0,V,8192):
            if name=='E' and not np.any((ids>=row)&(ids<row+8192)):continue
            yield f'{name}{row//8192}',(i,a+2*D*row,min(b,a+2*D*(row+8192)))
        if name=='E':
            for j in range(L):yield from layer_parts(j)
parts=dict(intervals())
known={}
for line in (HERE/'ranges10.log').read_text().splitlines():
    p,i,a,b,h=line.split()
    if p in parts:
        assert parts[p]==(int(i),int(a),int(b)) and p not in known
        known[p]=h
assert known.keys()==parts.keys()

def scratch():
    return Path(os.environ['GPTQ_TMP']).resolve()

def cached(p):
    old=os.environ.get('GPTQ_CACHE')
    return old and (Path(old)/p).is_file()

def location(p):
    return Path(os.environ['GPTQ_CACHE'])/p if cached(p) else scratch()/p

def wait_for(p):
    while not (scratch()/p).exists():
        if (scratch()/'stop').exists():raise RuntimeError('Downloader stopped')
        time.sleep(.5)

def wait(p):
    wait_for('ok'+p)
    return location(p)

def verify(p,path):
    i,a,b=parts[p]
    assert path.stat().st_size==b-a
    with path.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    assert h==known[p],f'Unexpected bytes in {p}'
    print(p,i,a,b,h,'cache' if cached(p) else 'network',flush=True)

def fetch(p):
    root=scratch()
    if p.startswith('L'):
        j=int(p[1:].split('_')[0])
        if j>0:wait_for(f'done{max(-1,j-4)}')
        if (root/f'done{j}').is_file():return
    if p.startswith('H') and not cached(p):
        j=int(p[1:])
        wait_for('done27' if j<4 else f'usedH{j-4}')
    path=location(p)
    if cached(p) or path.exists():verify(p,path)
    else:
        i,a,b=parts[p]
        url=f'{BASE}/model-{i:05d}-of-00002.safetensors'
        tmp=root/(p+'.partial')
        hdr=root/(p+'.http')
        for retry in range(6):
            cmd=['curl','-fsSL','--max-time','210','--max-filesize',str(b-a),
                 '-r',f'{a}-{b-1}',url,'-o',str(tmp),'-D',str(hdr)]
            if (subprocess.run(cmd).returncode==0 and tmp.stat().st_size==b-a and
                f'content-range: bytes {a}-{b-1}/{sizes[i]}' in hdr.read_text().lower().splitlines()):
                break
            time.sleep(3+retry*2)
        else:raise RuntimeError(f'Cannot fetch range {p}')
        hdr.unlink()
        verify(p,tmp)
        tmp.replace(path)
    (root/('ok'+p)).touch()

def guarded_fetch(p):
    if (scratch()/'stop').exists():return
    try:fetch(p)
    except BaseException:
        (scratch()/'stop').touch()
        raise

if __name__=='__main__':
    root=scratch()
    root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(5) as pool:list(pool.map(guarded_fetch,parts))

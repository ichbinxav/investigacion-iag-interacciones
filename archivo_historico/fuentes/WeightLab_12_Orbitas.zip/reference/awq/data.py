"""Public Qwen AWQ ranges. All intervals are [start, stop). Python 3.11+."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, json, os, subprocess, time
import numpy as np

HERE = Path(__file__).resolve().parent
REV = 'b25037543e9394b818fdfca67ab2a00ecc7dd641'
BASE = 'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-AWQ/resolve/' + REV
CFG = json.loads((HERE/'config.json').read_text())
D, M, V = CFG['hidden_size'], CFG['intermediate_size'], CFG['vocab_size']
L = CFG['num_hidden_layers']
qcfg = CFG['quantization_config']
assert (D,M,V,L) == (3584,18944,152064,28) and CFG['tie_word_embeddings'] is False
assert (qcfg['version'],qcfg['bits'],qcfg['group_size'],qcfg['zero_point']) == ('gemm',4,128,True)
sizes = {1:3996422976, 2:1574406784}
tables = ['model.embed_tokens.weight','lm_head.weight']
tensors = {}
for i in sizes:
    header = (HERE / f'a{i}').read_bytes()
    base = 8+int.from_bytes(header[:8],'little')
    assert base == len(header)
    end = base
    for name,val in json.loads(header[8:]).items():
        if name == '__metadata__': continue
        shape = tuple(val['shape'])
        dtype = {'I32':'<u4', 'F16':'<f2'}[val['dtype']]
        a,b = [k+base for k in val['data_offsets']]
        assert name not in tensors and a == end and b-a == np.prod(shape)*np.dtype(dtype).itemsize
        end = b
        tensors[name] = (i,a,b,shape,dtype)
    assert end == sizes[i]
assert len(tensors) == L*26 + 3
params = sum(int(np.prod(shape))*(8 if k.endswith('qweight') else 1)
             for k,(_,a,b,shape,_) in tensors.items() if not k.endswith(('qzeros','scales')))
assert params == 7615616512
def samples():
    ids = np.vstack([np.load(HERE.parent/(name+'.npy'))[:8] for name in ('test7','extra')])
    assert ids.shape == (16,129)
    return ids

def span(index):
    prefix = f'model.layers.{index}.'
    ranges = [(i,a,b) for k,(i,a,b,s,t) in tensors.items() if k.startswith(prefix) and t=='<u4']
    i,a,_ = min(ranges)
    j,_,b = max(ranges)
    assert i==j and len(ranges)==14 and b-a==sum(q-p for _,p,q in ranges)
    return i,a,b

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
            for j in range(L):yield f'L{j}',span(j)
parts = dict(intervals())

def scratch():
    return Path(os.environ['AWQ_TMP']).resolve()

def fetch(part):
    root = scratch()
    if part[0] in 'LH':
        j = int(part[1:]) if part[0]=='L' else L
        while j > 0 and not (root/f'done{j-4}').is_file() and j>=4:
            if (root/'stop').exists():return
            time.sleep(1)
        if part[0]=='L' and (root/f'done{j}').exists():return
    i,a,b=parts[part]
    path=root/part
    if path.exists() and path.stat().st_size==b-a:return
    url=f'{BASE}/model-{i:05d}-of-00002.safetensors'
    tmp=root/(part+'.partial')
    hdr=root/(part+'.http')
    for retry in range(6):
        cmd=['curl','-fsSL','--max-time','210','--max-filesize',str(b-a),
             '-r',f'{a}-{b-1}',url,'-o',str(tmp),'-D',str(hdr)]
        if (subprocess.run(cmd).returncode == 0 and tmp.stat().st_size==b-a and
            f'content-range: bytes {a}-{b-1}/{sizes[i]}' in hdr.read_text().lower().splitlines()):
            break
        time.sleep(3+retry*2)
    else:
        (root/'stop').touch()
        raise RuntimeError(f'Cannot fetch range {part}')
    hdr.unlink()
    with tmp.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    print(part,i,a,b,digest,flush=True)
    tmp.replace(path)

def wait(part):
    root = scratch()
    while not (root/part).exists():
        if (root/'stop').exists():raise RuntimeError('Downloader failed')
        time.sleep(.5)
    return root/part

if __name__=='__main__':
    root=scratch()
    root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(5) as pool:list(pool.map(fetch,parts))

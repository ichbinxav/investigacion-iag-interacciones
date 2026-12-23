"""Public Qwen2.5-7B, original BF16 parameters, FP32 evaluation with teacher forcing.
Use OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MALLOC_MMAP_THRESHOLD_=65536
PYTHONPATH=$PWD/.deps python -B robust/deeper/run.py from workspace root.
"""
import json, hashlib, subprocess, sys, os, time, resource, gc, ctypes
from pathlib import Path
import numpy as np
wd=Path(__file__).resolve().parent
sys.path.insert(0,str(wd.parent))
from model import attention,norm
T=time.time()
def info(*a):
 print(int(time.time()-T),'s',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'kiB',*a,flush=True)
loc=wd
cfg=json.loads((loc/'config.json').read_text())
raw=(loc/'head7').read_bytes()
shift=8+int.from_bytes(raw[:8],'little')
h=json.loads(raw[8:shift])
d=cfg['hidden_size'];w=cfg['intermediate_size']
url='https://huggingface.co/Qwen/Qwen2.5-7B/resolve/main/model-00001-of-00004.safetensors'
def off(k):
 a,b=h[k]['data_offsets'];assert h[k]['dtype']=='BF16'
 return shift+a,shift+b
manifest=dict(url=url,headerSHA=hashlib.sha256(raw[:shift]).hexdigest(),ranges={})
def stream(a,b):
 return subprocess.Popen(['curl','-fsSL','--max-time','350','--range',str(a)+'-'+str(b-1),url],stdout=subprocess.PIPE,bufsize=2**16)
def fetch(a,b,read,p=None):
 for i in range(3):
    if p is None:p=stream(a,b)
    dig=hashlib.sha256()
    def fill(array):
        view=memoryview(array).cast('B')
        if p.stdout.readinto(view)!=len(view):raise EOFError
        dig.update(view)
    try:
        read(fill)
        if p.stdout.read(1) or p.wait()!=0:raise EOFError
        manifest['ranges'][str(a)+'-'+str(b-1)]=dig.hexdigest()
        p.stdout.close()
        return
    except EOFError:
        p.kill();p.wait();p.stdout.close();p=None
        info('retry',a,b)
 raise IOError((a,b))
def bf(t):
 v=np.empty(t.shape,'<u4')
 np.left_shift(t,16,dtype='<u4',out=v)
 return v.view('<f4')
def embed(ids):
 end=int(ids.max())+1;x=np.empty((ids.size,d),'f')
 def read(fill):
    for j in range(0,end,512):
        v=np.empty((min(end-j,512),d),'<u2');fill(v)
        ii=np.where((ids>=j)&(ids<j+len(v)))[0]
        if len(ii):x[ii]=bf(v[ids[ii]-j])
 a=off('model.embed_tokens.weight')[0]
 fetch(a,a+2*d*end,read)
 return x
def attn(x,l,ids):
 s=f'model.layers.{l}.';a,b=off(s+'input_layernorm.weight')
 start=off(s+'post_attention_layernorm.weight')[0]
 stop=off(s+'self_attn.v_proj.weight')[1]
 r=stream(start,stop);v=np.empty(d,'<u2');fetch(a,b,lambda f:f(v))
 act=norm(x,bf(v),cfg['rms_norm_eps'])
 def consume(fill):
    nonlocal out,post
    v=np.empty(d,'<u2');fill(v);post=bf(v)
    def proj(key):
        k=s+'self_attn.'+key+'_proj'
        sh=h[k+'.weight']['shape'];bias=np.empty(sh[0],'<u2');fill(bias)
        y=np.empty((len(x),len(bias)),'f')
        for j in range(0,len(bias),512):
            u=np.empty((512,d),'<u2');fill(u);y[:,j:j+512]=act@bf(u).T
        return y+bf(bias)
    k=proj('k');O=np.empty((d,d),'<u2');fill(O)
    q=proj('q');v=proj('v');at=attention(q,k,v,cfg,*ids.shape)
    out=np.empty_like(x)
    for j in range(0,d,512):out[:,j:j+512]=at@bf(O[j:j+512]).T
 out=post=None
 fetch(start,stop,consume,r)
 x+=out
 return norm(x,post,cfg['rms_norm_eps'])
def mlp(act,l,p):
 s=f'model.layers.{l}.mlp.'
 a,b=off(s+'gate_proj.weight');aa,bb=off(s+'up_proj.weight');assert aa==b
 g=np.empty((len(act),w),'f')
 def read(fill):
    raw=np.empty((512,d),'<u2')
    for loop in range(2):
        for j in range(0,w,512):
            fill(raw);t=act@bf(raw).T
            if loop==0:
                g[:,j:j+512]=t/(1.+np.exp(-t))
            else:g[:,j:j+512]*=t
 fetch(a,bb,read,p)
 return g
def do(l,x,ids,matched=None):
 s=f'model.layers.{l}.mlp.'
 a,b=off(s+'gate_proj.weight');aa,bb=off(s+'up_proj.weight')
 p=stream(a,bb)
 act=attn(x,l,ids)
 info(l,'attention')
 g=mlp(act,l,p);del act
 info(l,'silu',float(np.std(g[:32])))
 gc.collect();ctypes.CDLL(None).malloc_trim(0)
 a,b=off(s+'down_proj.weight')
 y=np.empty_like(x)
 if l:
    import compare
    raw=np.empty((d,w),'<u2')
    fetch(a,b,lambda f:f(raw))
    info(l,'down weights')
    for j in range(0,d,64):y[:,j:j+64]=g@bf(raw[j:j+64]).T
    compare.run(l,g,raw,y,wd,bf,info,matched)
 else:
    def read(fill):
        v=np.empty((128,w),'<u2')
        for j in range(0,d,128):
            fill(v);y[:,j:j+128]=g@bf(v).T
    fetch(a,b,read)
 info(l,'reference',float(np.std(y)))
 x+=y
 assert np.isfinite(x).all()
 manifest['hidden_after_'+str(l)]=hashlib.sha256(x).hexdigest()
 (wd/('manifest.json' if matched is None else 'matched_manifest.json')).write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':
 ids=np.load(loc/'ids.npy')[::2].copy()
 assert ids.shape==(16,32)
 manifest.update(idsSHA=hashlib.sha256(ids).hexdigest(),selection='ids.npy[::2]',cal=256,test=256)
 x=embed(ids.ravel());info('embed')
 for l in range(2):
    do(l,x,ids)
    gc.collect();ctypes.CDLL(None).malloc_trim(0)
 info('done')

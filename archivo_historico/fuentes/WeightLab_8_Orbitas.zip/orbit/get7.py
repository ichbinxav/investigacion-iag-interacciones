from pathlib import Path
import numpy as np,subprocess,hashlib,sys,json,time
from attention7 import *
from scipy.special import expit
from tokenizers import Tokenizer
tmp=Path(sys.argv[1]);tmp.mkdir(exist_ok=True,parents=True)
base='https://huggingface.co/Qwen/Qwen2.5-7B/resolve/main/'
url=base+'model-00001-of-00004.safetensors'
cfg=json.load(open('larger/config.json'))
with open('larger/head7','rb') as f:
 n=int.from_bytes(f.read(8),'little');h=json.loads(f.read(n));shift=f.tell()
def off(k):
 a,b=h[k]['data_offsets'];assert h[k]['dtype']=='BF16'
 return a+shift,b+shift
def get(name,a,b):
 p=tmp/(name+'.bf16')
 if not p.exists():
    subprocess.run(['curl','-fsSL','--max-time','190','--retry','2','--range',str(a)+'-'+str(b-1),url,'-o',str(p)+'.part'],check=True)
    assert Path(str(p)+'.part').stat().st_size==b-a
    Path(str(p)+'.part').replace(p)
 assert p.stat().st_size==b-a
 with p.open('rb') as f:print(name,a,b,hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
 return p
def bf(u):return (u.astype('u4')<<16).view('f')
def sample():
 p=tmp/'tok7.json'
 if not p.exists():subprocess.run(['curl','-fsSL',base+'tokenizer.json','-o',str(p)],check=True)
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539'
 tok=Tokenizer.from_file(str(p));out=[]
 for part in ('validation','test'):
    ids=np.array(tok.encode(Path('corpus/wikitext-'+part+'.txt').read_text()[:350000],add_special_tokens=False).ids,dtype=np.int32)
    rows=ids[:len(ids)//32*32].reshape(-1,32)
    ok=np.flatnonzero(rows.max(1)<20000)
    assert len(ok)>=16
    take=ok[np.linspace(0,len(ok)-1,16,dtype=int)]
    print(part,len(ok),take.tolist(),flush=True)
    out.extend(rows[take])
 ids=np.array(out)
 assert len(set(map(tuple,ids)))==len(ids)
 np.save('larger/ids.npy',ids)
 return ids
def inputs(ids):
 d=cfg['hidden_size'];a=shift;p=get('embedding',a,a+(int(ids.max())+1)*2*d)
 x=bf(np.memmap(p,dtype='<u2',mode='r').reshape(-1,d)[ids.ravel()])
 s='model.layers.0.'
 a=off(s+'input_layernorm.weight')[0];b=off(s+'self_attn.v_proj.weight')[1]
 all0=get('first',a,b)
 def raw(key):
    k=s+key;l,r=off(k)
    return np.memmap(all0,dtype='<u2',mode='r',offset=l-a,shape=tuple(h[k]['shape']))
 def w(k):return bf(raw(k+'.weight'))
 def qkv(k):
    key='self_attn.'+k+'_proj'
    return act@w(key).T+bf(raw(key+'.bias'))
 eps=cfg['rms_norm_eps'];act=norm(x,w('input_layernorm'),eps)
 att=attention(*(qkv(i) for i in 'qkv'),cfg,*ids.shape)
 x+=att@w('self_attn.o_proj').T
 act=norm(x,w('post_attention_layernorm'),eps)
 gate=raw('mlp.gate_proj.weight');up=raw('mlp.up_proj.weight')
 X=np.empty((len(x),len(up)),dtype='f')
 for i in range(0,len(up),512):
    sl=slice(i,i+512);z=act@bf(gate[sl]).T
    X[:,sl]=(z*expit(z))*(act@bf(up[sl]).T)
 assert np.isfinite(X).all()
 np.save(tmp/'act7.npy',X)
 print('X',X.shape,X.std(),flush=True)
if __name__=='__main__':inputs(sample())

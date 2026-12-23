from pathlib import Path
import json,struct,hashlib,subprocess
raw=Path('header.bin').read_bytes()
hdr=json.loads(raw[8:]);hdr.pop('__metadata__')
URL='https://huggingface.co/Qwen/Qwen2.5-1.5B/resolve/main/model.safetensors'
def offsets(k):
 a,b=hdr[k]['data_offsets']
 return len(raw)+a,len(raw)+b
def names(layer):
 if layer==-1:return ['model.embed_tokens.weight']
 return [k for k in hdr if k.startswith('model.layers.'+str(layer)+'.') or (layer==9 and k=='model.norm.weight')]
def bounds(layer):
 v=[offsets(k) for k in names(layer)]
 l=min(a for a,b in v);r=max(b for a,b in v);assert r-l==sum(b-a for a,b in v)
 return l,r
def fetch(cache,layer):
 p=Path(cache)/(str(layer)+'.raw')
 l,r=bounds(layer);part=p.with_suffix('.part')
 if not p.exists():
    subprocess.run(['curl','-fsSL','--max-time','220','--retry','3','--range',str(l)+'-'+str(r-1),URL,'-o',str(part)],check=True)
    assert part.stat().st_size==r-l,(part.stat().st_size,r-l)
    part.replace(p)
 assert p.stat().st_size==r-l
 with p.open('rb') as f:d=hashlib.file_digest(f,'sha256').hexdigest()
 print('range',layer,l,r,d,flush=True)
 return p
if __name__=='__main__':
 import sys
 for v in sys.argv[2:]:fetch(sys.argv[1],int(v))

from pathlib import Path
import numpy as np,json,hashlib,os,subprocess
from concurrent.futures import ThreadPoolExecutor
entries={}
for i,v in enumerate(['header','head2','head3','head4'],1):
 with open(v,'rb') as f:
  off=int.from_bytes(f.read(8),'little')+8
  for k,t in json.loads(f.read(off-8)).items():
   if k=='__metadata__':continue
   a,b=t['data_offsets'];entries[k]=(i,a+off,b+off,t['shape'])
def jobs(layer):
 if layer==28: keys=['lm_head.weight','model.norm.weight']
 else: keys=[k for k in entries if k.startswith(f'model.layers.{layer}.')]
 parts=[]
 for i in range(1,5):
  ranges=sorted((a,b) for k,(j,a,b,s) in entries.items() if k in keys and j==i)
  while ranges:
   a,b=ranges.pop(0)
   while ranges and ranges[0][0]==b:b=ranges.pop(0)[1]
   for l in range(a,b,67108864):parts.append((i,l,min(b,l+67108864)))
 return parts
def name(t):return Path('s_%d_%d_%d'%t)
def fetch(t):
 i,l,h=t;p=name(t)
 if p.exists() and p.stat().st_size==h-l:return
 url=f'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/main/model-{i:05d}-of-00004.safetensors'
 hdr=str(p)+'.hdr';tmp=str(p)+'.tmp'
 subprocess.run(['curl','-fsSL','--retry','3','--max-time','150','--max-filesize',str(h-l),'-D',hdr,'-r',f'{l}-{h-1}',url,'-o',tmp],check=True)
 assert os.path.getsize(tmp)==h-l and f'bytes {l}-{h-1}/' in Path(hdr).read_text().lower()
 os.remove(hdr);os.replace(tmp,p)
def download(layer):
 with ThreadPoolExecutor(5) as pool:list(pool.map(fetch,jobs(layer)))
 print('downloaded',layer,flush=True)
def get(k):
 i,a,b,sh=entries[k];layer=int(k.split('.')[2]) if k.startswith('model.layers.') else 28
 out=bytearray()
 for job in jobs(layer):
  j,l,h=job
  if i!=j or b<=l or a>=h:continue
  with name(job).open('rb') as f:
   f.seek(max(a-l,0));out.extend(f.read(min(b,h)-max(l,a)))
 assert len(out)==b-a==np.prod(sh)*2
 return out
if __name__=='__main__':download(1);download(2)

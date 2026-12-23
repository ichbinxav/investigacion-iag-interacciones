import os,json,subprocess,hashlib,time,concurrent.futures as cf
info={}
for i in [1,2,3,4]:
 b=open('b'+str(i),'rb').read();base=8+int.from_bytes(b[:8],'little')
 for k,v in json.loads(b[8:base]).items():
  if k!='__metadata__':
   assert v['dtype']=='BF16'
   info[k]=(i,base+v['data_offsets'][0],base+v['data_offsets'][1],v['shape'])
def fetch(t):
 i,a,b,p=t
 if os.path.exists(p) and os.stat(p).st_size==b-a:return
 url=f'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/main/model-{i:05d}-of-00004.safetensors'
 subprocess.run(['curl','-fsSL','--max-time','260','--retry','4','-r',f'{a}-{b-1}',url,'-o',p+'.second'],check=True)
 assert os.stat(p+'.second').st_size==b-a
 print(p,i,a,b,hashlib.file_digest(open(p+'.second','rb'),'sha256').hexdigest(),flush=True);os.replace(p+'.second',p)
def spans(l):
 keys=[k for k in info if k.startswith(f'model.layers.{l}.') or l==27 and k=='model.norm.weight']
 for i in range(1,5):
  v=[info[k] for k in keys if info[k][0]==i]
  if v:
   a=min(t[1] for t in v);b=max(t[2] for t in v);assert b-a==sum(t[2]-t[1] for t in v)
   for j,start in enumerate(range(a,b,60000000)):yield i,start,min(start+60000000,b),f'L{l}_{i}_{j}'
def emb(j,head=False):
 i,a,b,_=info['lm_head.weight' if head else 'model.embed_tokens.weight'];return i,a+j*7168*8192,min(b,a+(j+1)*7168*8192),('H' if head else 'E')+str(j)
def run(t):
 p=t[-1]
 if p.startswith('L'):
  l=int(p[1:].split('_')[0])
  if l>=3:
   while not os.path.exists(f's{l-3}.npz'):time.sleep(1)
  if os.path.exists(f's{l}.npz'):return
 elif p.startswith('H'):
  while not os.path.exists('s26.npz'):time.sleep(1)
 fetch(t)
if __name__=='__main__':
 print(sum(v[2]-v[1] for v in info.values())//2,flush=True)
 with cf.ThreadPoolExecutor(12) as pool:list(pool.map(run,[*[emb(j) for j in range(3)],*[t for l in range(28) for t in spans(l)],*[emb(j,True) for j in range(19)]]))

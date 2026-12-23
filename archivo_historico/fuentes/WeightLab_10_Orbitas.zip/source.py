import os,json,subprocess,hashlib,time,concurrent.futures as cf
info={}
for i in [1,2]:
 if not os.path.isfile('g'+str(i)):continue
 b=open('g'+str(i),'rb').read();base=8+int.from_bytes(b[:8],'little')
 for k,v in json.loads(b[8:base]).items():
  if k!='__metadata__':info[k]=(i,base+v['data_offsets'][0],base+v['data_offsets'][1],v['shape'])
def fetch(t):
 i,a,b,p=t
 if os.path.exists(p) and os.stat(p).st_size==b-a:return
 url=f'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/main/model-{i:05d}-of-00002.safetensors'
 subprocess.run(['curl','-fsSL','--max-time','210','--retry','4','-r',f'{a}-{b-1}',url,'-o',p+'.part'],check=True)
 assert os.stat(p+'.part').st_size==b-a
 print(p,i,a,b,hashlib.file_digest(open(p+'.part','rb'),'sha256').hexdigest(),flush=True);os.replace(p+'.part',p)
def spans(l):
 keys=[k for k in info if k.startswith(f'model.layers.{l}.') and k.endswith(('g_idx','qweight','qzeros'))]
 for i in [1,2]:
  v=[info[k] for k in keys if info[k][0]==i]
  if v:
   a=min(t[1] for t in v);b=max(t[2] for t in v);assert b-a==sum(t[2]-t[1] for t in v)
   yield i,a,b,f'L{l}_{i}'
def small(i):
 a=info['model.embed_tokens.weight' if i==1 else 'lm_head.weight'][2]
 return i,a,max(v[2] for v in info.values() if v[0]==i),'small'+str(i)
def emb(j,head=False):
 i,a,b,_=info['lm_head.weight' if head else 'model.embed_tokens.weight'];return i,a+j*7168*8192,min(b,a+(j+1)*7168*8192),('H' if head else 'E')+str(j)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(8) as pool:
  jobs=[small(1),small(2),*[emb(j) for j in range(3)],*[t for l in range(28) for t in spans(l)]]
  list(pool.map(fetch,jobs))
  while not os.path.exists('layer10.npz'):time.sleep(2)
  list(pool.map(fetch,[emb(j,True) for j in range(19)]))

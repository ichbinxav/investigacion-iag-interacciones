from source16 import *
aw={}
for i in [1,2]:
 b=open('aw'+str(i),'rb').read();base=8+int.from_bytes(b[:8],'little')
 for k,v in json.loads(b[8:base]).items():
  if k!='__metadata__':aw[k]=(i,base+v['data_offsets'][0],base+v['data_offsets'][1],v['shape'],v['dtype'])
def parts(l):
 if l<0 or l==28:
  i,a,b,s,t=aw['lm_head.weight' if l==28 else 'model.embed_tokens.weight']
  for j in range(19 if l==28 else 12):
   yield i,a+j*8192*7168,min(b,a+(j+1)*8192*7168)
  return
 r=sorted([v[:3] for k,v in aw.items() if k.startswith(f'model.layers.{l}.') or l==27 and k=='model.norm.weight'])
 i,a,b=r[0]
 for f,u,v in r[1:]:
  if i==f and u==b and v-a<60000000:b=v
  else:yield i,a,b;i,a,b=f,u,v
 yield i,a,b
def path(t):return '/tmp/aw%d_%d'%t[:2]
def get(t):
 i,a,b=t;p=path(t)
 if os.path.exists(p) and os.stat(p).st_size==b-a:return
 url=f'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-AWQ/resolve/main/model-{i:05d}-of-00002.safetensors'
 subprocess.run(['curl','-fsSL','--max-time','500','--retry','4','-r',f'{a}-{b-1}',url,'-o',p+'.part'],check=True)
 assert os.stat(p+'.part').st_size==b-a
 print(t,hashlib.file_digest(open(p+'.part','rb'),'sha256').hexdigest(),flush=True);os.replace(p+'.part',p)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as pool:
  for l in range(-1,29):
   if l>=5:
    while not os.path.exists(f'awdone{l-5}'):time.sleep(2)
   list(pool.map(get,parts(l)))

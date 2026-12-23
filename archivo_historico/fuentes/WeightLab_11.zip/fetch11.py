import json,subprocess,hashlib,os
url='https://huggingface.co/Qwen/Qwen2.5-7B/resolve/main/model-00001-of-00004.safetensors'
def fetch(name,a,b):
 p=name+'.raw'
 if not os.path.exists(p):subprocess.run(['curl','-fsSL','--retry','2','--max-time','180','--range',f'{a}-{b-1}',url,'-o',p],check=True)
 assert os.path.getsize(p)==b-a
 print(name,a,b,hashlib.file_digest(open(p,'rb'),'sha256').hexdigest(),flush=True)
fetch('head11',0,100000)
b=open('head11.raw','rb').read();base=8+int.from_bytes(b[:8],'little');h=json.loads(b[8:base])
if __name__=='__main__':
 fetch('emb11',base,base+8192*7168)
 for i in [0,1]:
  k='model.layers.%d.'%i
  for tag,n,m in [('a','self_attn.k_proj.bias','self_attn.v_proj.weight'),('n','input_layernorm.weight','input_layernorm.weight')]:
   fetch(tag+str(i),base+h[k+n]['data_offsets'][0],base+h[k+m]['data_offsets'][1])

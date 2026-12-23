"""240 estados reales del 7B (cuerpo GPTQ) x salida original leida por rangos: puntuaciones exactas, a 4 bits y a 8 bits."""
import sys,json,struct,time,urllib.request,numpy as np,torch
from concurrent.futures import ThreadPoolExecutor
torch.set_num_threads(4)
B='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/e9c932ac1893a49ae0fc497ad6e1e86e2e39af20/'
def rng(f,a,b):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(B+f,headers={'Range':f'bytes={a}-{b-1}'}),timeout=60) as r: d=r.read()
            assert len(d)==b-a; return d
        except Exception as e: err=e; time.sleep(2*k+1)
    raise err
for f in('model-00002-of-00002.safetensors','model-00001-of-00002.safetensors'):
    n=struct.unpack('<Q',rng(f,0,8))[0]; H=json.loads(rng(f,8,8+n))
    if 'lm_head.weight' in H: s0=8+n+H['lm_head.weight']['data_offsets'][0]; assert H['lm_head.weight']['dtype']=='F16' and H['lm_head.weight']['shape']==[152064,3584]; break
def quant(w,bits,pasos=12):
    x=w.view(-1,128); nm=2**bits-1; lo=x.amin(1).clamp(max=0); hi=x.amax(1).clamp(min=0); best=torch.full((len(x),),1e30); out=torch.empty_like(x)
    for k in range(pasos if bits<8 else 1):
        c=1-0.03*k; s=((hi-lo)*c/nm).clamp(min=1e-12); z=(-lo*c/s).round(); q=(((x/s[:,None])+z[:,None]).round().clamp(0,nm)-z[:,None])*s[:,None]; e=((q-x)**2).sum(1); m=e<best; best[m]=e[m]; out[m]=q[m]
    return out.view_as(w)
h=torch.from_numpy(np.load(sys.argv[1])).float(); t0=time.time(); Z={k:np.empty((len(h),152064),'f') for k in('orig','q4','q8')}; C=4096
with ThreadPoolExecutor(6) as ex:
    fut=[]; pend=list(range(0,152064,C)); get=lambda a:rng(f,s0+a*7168,s0+min(a+C,152064)*7168)
    for i,a in enumerate(pend):
        while len(fut)<min(6,len(pend)-i): fut.append(ex.submit(get,pend[i+len(fut)]))
        w=torch.from_numpy(np.frombuffer(fut.pop(0).result(),'<f2').astype('f')).view(-1,3584); b=a+len(w)
        Z['orig'][:,a:b]=(h@w.T).numpy(); Z['q4'][:,a:b]=(h@quant(w,4).T).numpy(); Z['q8'][:,a:b]=(h@quant(w,8).T).numpy()
        if i%6==0: print(b,round(time.time()-t0),flush=True)
np.savez(sys.argv[2],**Z); print('fin',time.time()-t0)

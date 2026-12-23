"""WL28: formato real de la capa de salida con 4 u 8 bits por fila, lector y constructor.
Cabecera 32 B | 19.008 B: un bit por fila (1 = 8 bits) | filas en orden: 28 escalas f16, 28 puntos cero (4 u 8 bits), 3.584 codigos (4 u 8 bits).
Fila de 4 bits: 1.862 B. Fila de 8 bits: 3.668 B."""
import sys,json,struct,time,hashlib,urllib.request,numpy as np,torch
from concurrent.futures import ThreadPoolExecutor
V,N,G=152064,3584,128; MAGIA=b'WL28HEAD'; F4,F8=1862,3668
B='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/e9c932ac1893a49ae0fc497ad6e1e86e2e39af20/'
def rng(f,a,b):
    for k in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(B+f,headers={'Range':f'bytes={a}-{b-1}'}),timeout=60) as r: d=r.read()
            assert len(d)==b-a; return d
        except Exception as e: err=e; time.sleep(2*k+1)
    raise err
def salida(C=4096):
    for f in('model-00002-of-00002.safetensors','model-00001-of-00002.safetensors'):
        n=struct.unpack('<Q',rng(f,0,8))[0]; H=json.loads(rng(f,8,8+n))
        if 'lm_head.weight' in H: break
    e=H['lm_head.weight']; assert e['dtype']=='F16' and e['shape']==[V,N]; s=8+n+e['data_offsets'][0]
    with ThreadPoolExecutor(6) as ex:
        P=list(range(0,V,C)); fut=[]
        for i,a in enumerate(P):
            while len(fut)<min(6,len(P)-i): fut.append(ex.submit(lambda a:rng(f,s+a*2*N,s+min(a+C,V)*2*N),P[i+len(fut)]))
            yield a,np.frombuffer(fut.pop(0).result(),'<f2').reshape(-1,N)
def cuantiza(w,bits):
    """w: tensor (filas,N). Devuelve escalas f16, puntos cero y codigos."""
    x=w.reshape(-1,G); nm=2**bits-1; lo=x.amin(1).clamp(max=0); hi=x.amax(1).clamp(min=0); best=torch.full((len(x),),1e30,device=x.device); S=torch.zeros_like(best); Z=torch.zeros_like(best); Q=torch.zeros_like(x)
    for k in range(12 if bits<8 else 1):
        c=1-0.03*k; s=((hi-lo)*c/nm).clamp(min=1e-7).half().float(); z=(-lo*c/s).round().clamp(0,nm); q=((x/s[:,None]).round()+z[:,None]).clamp(0,nm); e=(((q-z[:,None])*s[:,None]-x)**2).sum(1); m=e<best
        best[m]=e[m]; S[m]=s[m]; Z[m]=z[m]; Q[m]=q[m]
    return S.reshape(-1,28).half(),Z.reshape(-1,28).to(torch.uint8),Q.reshape(-1,N).to(torch.uint8)
def restaura(s,z,q): return ((q.reshape(-1,28,G).float()-z[:,:,None].float())*s[:,:,None].float()).reshape(-1,N)
par=lambda u:u[:,::2]|(u[:,1::2]<<4)
def tam(K): return 32+V//8+(V-K)*F4+K*F8
def desplaz(m): return 32+V//8+np.r_[0,np.where(m,F8,F4).cumsum()[:-1]]
def construye(masks,carpeta,dev):
    out={k:np.memmap(f'{carpeta}/{k}.bin','u1','w+',shape=(tam(int(m.sum())),)) for k,m in masks.items()}; of={k:desplaz(m) for k,m in masks.items()}
    for k,m in masks.items(): out[k][:32]=np.frombuffer(MAGIA+struct.pack('<4I',V,N,int(m.sum()),G)+bytes(8),'u1'); out[k][32:32+V//8]=np.packbits(m,bitorder='little')
    for a,w in salida():
        x=torch.from_numpy(w.astype('f')).to(dev); T={}
        for b in(4,8):
            s,z,q=(t.cpu().numpy() for t in cuantiza(x,b)); s=s.astype('<f2').view('u1').reshape(len(s),56); T[b]=np.concatenate([s,par(z) if b==4 else z,par(q) if b==4 else q],1)
        assert T[4].shape[1]==F4 and T[8].shape[1]==F8
        for k,m in masks.items():
            for b in(4,8):
                r=np.flatnonzero(m[a:a+len(w)]==(b==8))
                if len(r): out[k][(of[k][a+r][:,None]+np.arange(T[b].shape[1]))]=T[b][r]
    for o in out.values(): o.flush()
class Lector:
    def __init__(s,ruta):
        s.d=np.memmap(ruta,'u1','r'); v,n,K,g=struct.unpack('<4I',s.d[8:24].tobytes()); assert s.d[:8].tobytes()==MAGIA and (v,n,g)==(V,N,G)
        s.m=np.unpackbits(np.asarray(s.d[32:32+V//8]),bitorder='little').astype(bool); assert s.m.sum()==K and len(s.d)==tam(K); s.o=desplaz(s.m)
    def filas(s,a,b):
        w=np.empty((b-a,N),'f'); abre=lambda u:np.stack([u&15,u>>4],2).reshape(len(u),-1)
        for ocho in(False,True):
            r=np.flatnonzero(s.m[a:b]==ocho)
            if not len(r): continue
            u=np.asarray(s.d[s.o[a+r][:,None]+np.arange(F8 if ocho else F4)]); e=u[:,:56].copy().view('<f2').astype('f'); z=u[:,56:84] if ocho else abre(u[:,56:70]); q=u[:,84:] if ocho else abre(u[:,70:])
            w[r]=((q.reshape(-1,28,G).astype('f')-z[:,:,None].astype('f'))*e[:,:,None]).reshape(-1,N)
        return w
if __name__=='__main__':
    c=sys.argv[1]; S=np.load(c+'/sensibilidad.npz')['sens']; J=np.array(json.load(open(c+'/calib.json'))['idioma']); tok=np.load(c+'/calib.npy'); LG=['en','es','zh','ko','ar','hi']; nd=np.concatenate([np.arange((J==l).sum()) for l in LG]); cal=nd<15
    pm=np.load(c+'/sensibilidad.npz')['pmedia']; fr=np.stack([np.bincount(tok[cal&(J==l)].ravel(),minlength=V)/(cal&(J==l)).sum() for l in LG])
    def top(s,K): m=np.zeros(V,bool); m[np.argsort(-s,kind='stable')[:K]]=1; return m
    M={f'wl28_{K}':top(S.mean(0),K) for K in(15000,30000,45972)}; extra={'frec_30000':top(fr.mean(0)+1e-9*pm.mean(0),30000),'ingles_30000':top(S[0],30000)}
    np.savez_compressed(c+'/seleccion.npz',vistas=np.bincount(tok.ravel(),minlength=V)>0,**M,**extra)
    t=time.time(); construye(M,c,sys.argv[2]); print('construido',round(time.time()-t),'s'); 
    for k in M: d=open(f'{c}/{k}.bin','rb').read(); print(k,len(d),hashlib.sha256(d).hexdigest())

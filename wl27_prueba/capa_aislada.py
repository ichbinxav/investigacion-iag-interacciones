"""Capa de salida aislada en Metal. modos: fp16 | wl27 | int4 | wl27_expandida (se pasa a FP16 al cargar) | wl27_al_vuelo (se expande por trozos en cada token) | exacto
Los valores de int4 se derivan de WL27: aqui solo cuentan memoria y tiempo, no calidad."""
import sys,zipfile,time,json,hashlib,os,numpy as np,torch
modo,zp,pk=sys.argv[1:4]; R,W=152064,3584; M=torch.mps; t=time.perf_counter
sinc=lambda: M.synchronize()
t0=t(); raw=np.frombuffer(zipfile.ZipFile(zp).open('WL27_Qwen_GPTQ_Head.bin').read(),'u1'); t_leer=t()-t0
assert hashlib.sha256(raw).hexdigest()=='7e620b037cd9841cc691591e6e6c3785eecefc73c6b6059e83782905944e5292'
bl=raw[16:].reshape(-1,154120); hi=np.unpackbits(bl[:,:8],axis=1,bitorder='little').astype(bool); sz=np.where(hi,3640,1848)
off=(24+np.arange(2376)[:,None]*154120+np.c_[np.zeros(2376,int),sz.cumsum(1)[:,:-1]]).ravel(); hi=hi.ravel()
def dec(a,b):
    w=np.empty((b-a,W),'f')
    for v,n in ((True,W),(False,W//2)):
        r=np.flatnonzero(hi[a:b]==v); o=off[a:b][r][:,None]; s=raw[o+np.arange(56)].copy().view('<f2').astype('f'); q=raw[o+56+np.arange(n)]
        if not v: q=np.stack([q&15,q>>4],2).reshape(len(r),W)
        w[r]=((q.reshape(len(r),28,128)-np.float32(127.5 if v else 7.5))*s[:,:,None]).reshape(len(r),W)
    return w
SRC='''#include <metal_stdlib>
using namespace metal;
// una entrada: producto escalar directo por fila
kernel void una(device float* out[[buffer(0)]],device const float4* x[[buffer(1)]],device const uchar* d[[buffer(2)]],device const uint* off[[buffer(3)]],uint r[[thread_position_in_grid]]){
 uint o=off[r]; bool hi=o&1u; o&=~1u; device const half* sc=(device const half*)(d+o); device const uchar4* q=(device const uchar4*)(d+o+56); float acc=0;
 for(uint g=0;g<28;g++){ float s=0; device const float4* v=x+g*32u;
  if(hi) for(uint i=0;i<32;i++) s+=dot(v[i],float4(q[g*32+i])-127.5f);
  else for(uint i=0;i<16;i++){ uchar4 c=q[g*16+i],l=c&uchar4(15),h=c>>4; s+=dot(v[2*i],float4(l.x,h.x,l.y,h.y)-7.5f)+dot(v[2*i+1],float4(l.z,h.z,l.w,h.w)-7.5f); }
  acc+=s*float(sc[g]); }
 out[r]=acc; }
// 16 entradas: cada peso se decodifica una vez y multiplica a las 16. x va traspuesta: [3584][16]
kernel void lote16(device float* out[[buffer(0)]],device const float4x4* x[[buffer(1)]],device const uchar* d[[buffer(2)]],device const uint* off[[buffer(3)]],uint r[[thread_position_in_grid]]){
 uint o=off[r]; bool hi=o&1u; o&=~1u; device const half* sc=(device const half*)(d+o); device const uchar* q=d+o+56; float4x4 acc(0.f);
 for(uint g=0;g<28;g++){ float4x4 a(0.f); uint k=g*128u;
  if(hi) for(uint i=0;i<128;i++) a+=x[k+i]*(float(q[k+i])-127.5f);
  else for(uint i=0;i<64;i++){ uchar c=q[k/2+i]; a+=x[k+2*i]*(float(c&15)-7.5f)+x[k+2*i+1]*(float(c>>4)-7.5f); }
  acc+=a*float(sc[g]); }
 for(uint b=0;b<16;b++) out[b*152064u+r]=acc[b>>2][b&3]; }'''
norm=np.load(pk+'/WL27/normalizer.npy'); x=np.load(pk+'/WL26/qwen/state27.npy',mmap_mode='r')[0].copy(); x=(x/np.sqrt((x**2).mean(1,keepdims=True)+1e-6)*norm).astype('f')
X=torch.from_numpy(x).to('mps'); sinc(); m0=M.current_allocated_memory(); d0=M.driver_allocated_memory(); t0=t()
def empaq(b,o):
    D=torch.from_numpy(b.copy()).to('mps'); O=torch.from_numpy(o.astype('i4')).to('mps'); L=M.compile_shader(SRC)
    def f(z):
        n=len(z)
        if n==1: y=torch.empty(R,device='mps'); L.una(y,z.clone().view(-1),D,O,threads=R); return y.view(1,R)
        y=torch.empty(16*R,device='mps'); u=torch.zeros(16,W,device='mps'); u[:n]=z; L.lote16(y,u.T.contiguous(),D,O,threads=R); return y.view(16,R)[:n]
    return f
def fp16():
    H=torch.empty(R,W,dtype=torch.float16,device='mps')
    for a in range(0,R,8192): H[a:a+8192]=torch.from_numpy(dec(a,min(R,a+8192)).astype('f2')).to('mps')
    return lambda z:(z.half()@H.T).float()
if modo in('wl27','exacto'): f=empaq(raw,off|hi)
elif modo=='int4':
    p=np.empty((R,1848),'u1')
    for a in range(0,R,8192):
        w=dec(a,min(R,a+8192)).reshape(-1,28,128); s=np.maximum(np.abs(w).max(2)/7.5,6e-8).astype('<f2'); q=np.clip(np.rint(w/s.astype('f')[:,:,None]+7.5),0,15).astype('u1').reshape(len(w),W)
        p[a:a+8192,:56]=s.view('u1').reshape(len(w),56); p[a:a+8192,56:]=q[:,::2]|(q[:,1::2]<<4)
    t0=t(); f=empaq(p.ravel(),np.arange(R)*1848)
elif modo=='wl27_al_vuelo':
    D=torch.from_numpy(raw.copy()).to('mps'); I=[]
    for a in range(0,R,8192):
        b=min(R,a+8192); I.append((a,b,[(v,torch.from_numpy(np.flatnonzero(hi[a:b]==v)).to('mps'),torch.from_numpy(off[a:b][hi[a:b]==v]).to('mps')) for v in(True,False)]))
    e56=torch.arange(56,device='mps')
    def f(z):
        y=torch.empty(len(z),R,device='mps')
        for a,b,P in I:
            for v,r,o in P:
                s=D[o[:,None]+e56].reshape(len(r),28,2).contiguous().view(torch.float16).float(); q=D[o[:,None]+56+torch.arange(W if v else W//2,device='mps')]
                if not v: q=torch.stack([q&15,q>>4],2)
                y[:,a+r]=z@((q.reshape(len(r),28,128).float()-(127.5 if v else 7.5))*s).reshape(len(r),W).T
        return y
else: f=fp16()
sinc(); t_prep=t()-t0; m1=M.current_allocated_memory()
if modo=='exacto':
    e=0
    for b in(1,16):
        y=f(X[:b]).cpu().numpy()
        for a in range(0,R,16384): e=max(e,float(np.abs(y[:,a:a+16384]-x[:b]@dec(a,min(R,a+16384)).T).max()))
    print(json.dumps(dict(error_max_logit=e))); sys.exit()
T={}
for b in(1,4,16):
    f(X[:b]); f(X[:b]); sinc(); v=[]
    for _ in range(5 if modo=='wl27_al_vuelo' else 20): s=t(); f(X[:b]); sinc(); v.append(1e3*(t()-s))
    T[b]=[round(k,3) for k in v]
print(json.dumps(dict(modo=modo,MB_residentes=round((m1-m0)/1e6,1),MB_pico_controlador=round((M.driver_allocated_memory()-d0)/1e6,1),s_leer_archivo=round(t_leer,2),s_preparar=round(t_prep,2),carga_sistema=round(os.getloadavg()[0],1),ms={b:round(float(np.median(v)),2) for b,v in T.items()},crudo=T)))

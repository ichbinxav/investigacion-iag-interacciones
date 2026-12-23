# decodificador EXL3 (codebook mcg) en CPU, escrito a partir del codigo publico; compara con el peso original
import sys,json,struct,urllib.request as U,numpy as np,torch,time;torch.set_num_threads(2)
sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib')
import modelo as M
from scipy.linalg import hadamard
P=M.Pesos('base');H=hadamard(128).astype('f')/128**.5
def rr(m,a,z):return U.urlopen(U.Request(f'https://huggingface.co/{m}/resolve/main/model.safetensors',headers={'Range':f'bytes={a}-{z}','User-Agent':'python'}),timeout=40).read(z-a+1)
perm=[]
for t in range(32):
    r0=(t%4)*2;c0=t//4
    for c in(c0,c0+8):
        for r in(r0,r0+1,r0+8,r0+9):perm.append(r*16+c)
perm=np.array(perm)
def dec(T,suh,svh):
    a,b,k=T.shape;K=k//16;w=T.astype('<u2').reshape(-1,k)
    w=w.reshape(-1,k//2,2)[:,:,::-1].reshape(-1,k)          # SWAP16
    bits=np.unpackbits(w.astype('>u2').view('u1').reshape(len(w),-1),axis=1)  # flujo MSB primero
    idx=(np.arange(256)[:,None]*K+K-16+np.arange(16))%(256*K)
    out=np.empty((len(w),256),'f')
    for i in range(0,len(w),1024):
        x=(bits[i:i+1024][:,idx].astype('u4')<<np.arange(15,-1,-1,dtype='u4')).sum(2).astype('u4')
        x=(x*np.uint32(0xCBAC1FED));x=(x&np.uint32(0x8fff8fff))^np.uint32(0x3b603b60)
        h=np.ascontiguousarray(x).view('<f2').reshape(x.shape+(2,)).astype('f');out[i:i+1024][:,perm]=h.sum(2)
    W=out.reshape(a,b,16,16).transpose(0,2,1,3).reshape(a*16,b*16)
    W=np.einsum('ij,gjn->gin',H,W.reshape(-1,128,b*16)).reshape(a*16,b*16)*suh[:,None]
    W=(W.reshape(a*16,-1,128)@H).reshape(a*16,b*16)*svh[None];return W.T
for bp in('3.0','4.0'):
    m=f'blockblockblock/Qwen2.5-0.5B-Instruct-exl3-{bp}bpw';n=struct.unpack('<Q',rr(m,0,7))[0];h=json.loads(rr(m,8,7+n))
    for L,q in((3,'self_attn.q_proj'),(12,'self_attn.k_proj'),(12,'mlp.up_proj')):
        k=f'model.layers.{L}.{q}.';g={}
        for s in('trellis','suh','svh'):
            e=h[k+s];a,z=e['data_offsets'];g[s]=np.frombuffer(rr(m,8+n+a,7+n+z),{'I16':'<i2','F16':'<f2'}[e['dtype']]).reshape(e['shape'])
        t=time.time();Y=dec(g['trellis'].view('<u2'),g['suh'].astype('f'),g['svh'].astype('f'));W=P.mat(k[:-1]);print(bp,k,W.shape,'error relativo %.5f'%(np.square(W-Y).sum()/np.square(W).sum()),'%.2f s'%(time.time()-t),flush=True)

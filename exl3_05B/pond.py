# error ponderado reservado, capa L, entradas del modelo ORIGINAL: comps (calibrado con tres 0-95) frente a EXL3 publico
import sys,json,struct,time,resource,numpy as np,torch;T0=time.time()
B="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/"
S='/private/tmp/claude-501/s/042050857586/scratchpad/';sys.path[:0]=[B+'estados64',S+'compensacion/lib']
src=open(S+'revision_rondas/critico/dec.py').read().split("for bp in(")[0];exec(src)
import comp,comp64 as K
from concurrent.futures import ThreadPoolExecutor
comp.POOL=ThreadPoolExecutor(2);torch.set_num_threads(2);LY=3
e=P.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];mm=P.st.mm[P.st.off+a:P.st.off+z].view('i2').reshape(e['shape'])
def corre(ids):
    x=torch.from_numpy(np.array(mm[ids])).view(torch.bfloat16).float()
    for i in range(LY):
        w=P.capa(i);x=torch.cat([M.paso(y,w) for y in x.split(8)])
    w=P.capa(LY);h1=torch.zeros(896,896);h2=torch.zeros(896,896)
    for y in x.split(8):
        q=M.e_qkv(y,w);M.gram(q,h1);r=M.s_o(y,M.e_o(q,w),w);M.gram(M.e_mlp(r,w),h2)
    n=x.shape[0]*x.shape[1];return h1.numpy()/n,h2.numpy()/n
ct=np.load(B+'textos_nuevos/ids_cal.npy').astype('i8');cw=np.load(B+'ids_cal.npy').astype('i8')
Hc=corre(ct[:96,:-1]);print('cal',round(time.time()-T0),flush=True);Ht=corre(ct[160:192,:-1]);Hw=corre(cw[160:192,:-1]);print('H',round(time.time()-T0),flush=True)
for bp in(3,4):
    m=f'blockblockblock/Qwen2.5-0.5B-Instruct-exl3-{bp}.0bpw';n=struct.unpack('<Q',rr(m,0,7))[0];h=json.loads(rr(m,8,7+n))
    for q,j in(('self_attn.q_proj',0),('self_attn.k_proj',0),('self_attn.v_proj',0),('mlp.up_proj',1)):
        k=f'model.layers.{LY}.{q}.';g={}
        for s in('trellis','suh','svh'):
            e=h[k+s];a,z=e['data_offsets'];g[s]=np.frombuffer(rr(m,8+n+a,7+n+z),{'I16':'<i2','F16':'<f2'}[e['dtype']]).reshape(e['shape'])
        with np.errstate(all='ignore'):Yx=dec(g['trellis'].view('<u2'),g['suh'].astype('f'),g['svh'].astype('f'))
        W=P.mat(k[:-1]);Yc,O,_=K.cuantiza(W,bp,H=Hc[j]);assert np.isfinite(Yx).all()
        E=lambda Y,H:comp.error(W,Y,H[j]);r=[E(Yc,Ht),E(Yx,Ht),E(Yc,Hw),E(Yx,Hw)]
        print(bp,q,'tres comps %.6f exl3 %.6f razon %.3f | wiki comps %.6f exl3 %.6f razon %.3f'%(r[0],r[1],r[0]/r[1],r[2],r[3],r[2]/r[3]),round(time.time()-T0),flush=True)
print('RSS MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)

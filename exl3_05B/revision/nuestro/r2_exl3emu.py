import sys,json,time,pathlib;T0=time.time();A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A),str(A.parents[2]/'compensacion_05B/estados64')]
import warnings;warnings.filterwarnings('ignore');import numpy as np,comp64 as K,emula as X,propio as P
TMP='/private/tmp/claude-501/s/042050857586/scratchpad/rev_nuestro_tmp/';b=int(sys.argv[1]);ms=sys.argv[2].split(',');w=P.capa(0);J=lambda n:json.load(open(A.parents[1]/f'resultados/{n}.json'))['err']
s=lambda W,Y:float(np.square(W-Y,dtype='f8').sum()/np.square(W,dtype='f8').sum())
def e(W,Y,H):E=(W-Y).astype('f8');H=H.astype('f8');W=W.astype('f8');return float(((E@H)*E).sum()/((W@H)*W).sum())
if __name__=='__main__':
 g=np.random.default_rng(3).standard_normal((3000,256)).astype('f');v=[(float(np.square(X.tes(g*q,b)/q-g).mean()),q) for q in(.8,.9,1.,1.1,1.2,1.24,1.3)];z=np.random.default_rng(4).standard_normal((3000*2,128)).astype('f');print('gaussiana pura: EXL3 emulado %.6f (escala %.2f); nuestro 64 estados %.6f; limite %.6f'%(*min(v),s(z,K.cuantiza(z,b)[0]),4.**-b),round(time.time()-T0),flush=True)
 for m in ms:
  H=np.load(TMP+dict(q='H0_qkv',k='H0_qkv',v='H0_qkv',o='H0_o_orig',g=f'H0_mlp_{b}',u=f'H0_mlp_{b}')[m[0]]+'.npy');n={'q':'self_attn.q_proj','k':'self_attn.k_proj','v':'self_attn.v_proj','o':'self_attn.o_proj','g':'mlp.gate_proj','u':'mlp.up_proj'}[m[0]]
  W=np.ascontiguousarray(w[n+'.weight'].numpy());Yx,gs=X.convierte(W,H,b);Yo=K.cuantiza(W,b,H=H)[0];Yn=K.cuantiza(W,b)[0]
  print(b,n,'| simple EXL3 emulado %.5f, publico %.5f | nuestro %.5f | sin compensar: nuestro %.5f || ponderado EXL3 emulado %.4e nuestro %.4e razon %.3f | sin comp nuestro %.4e | razon simple %.3f'%(s(W,Yx),J(f'exl3_{b}')['0.'+n],s(W,Yo),s(W,Yn),e(W,Yx,H),e(W,Yo,H),e(W,Yo,H)/e(W,Yx,H),e(W,Yn,H),s(W,Yo)/s(W,Yx)),round(time.time()-T0),flush=True)

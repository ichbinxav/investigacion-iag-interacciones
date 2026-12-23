"""Rehace la capa 0 de comps4 en CPU con paso y Gram propios; compara err con resultados/comps4.json. Guarda las Hessianas de 896 en temporal."""
import sys,json,time,pathlib;T0=time.time();A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A),str(A.parents[2]/'compensacion_05B/estados64')]
import numpy as np,torch,comp64 as K,comp,propio as P
b=int(sys.argv[1]);solo=len(sys.argv)>2;TMP='/private/tmp/claude-501/s/042050857586/scratchpad/rev_nuestro_tmp/'
ids=np.load(A.parents[1]/'ids_cal.npy').astype('i8');E=P.T('model.embed_tokens.weight');x=E[torch.from_numpy(ids)];del E
ref=json.load(open(A.parents[1]/f'resultados/comps{b}.json'))['err'];w=P.capa(0);t=lambda:round(time.time()-T0)
print('embebido: max |x| %.3f; perdida al pasar a float16 %.2e; menores que 6e-5: %.4f%%'%(x.abs().max(),float((x.half().float()-x).norm()/x.norm()),100*float((x.abs()<6e-5).float().mean())))
def gram(f,n):
 H=torch.zeros(n,n)
 for j in range(0,250,5):e=f(x[j:j+5]).reshape(-1,n);H.addmm_(e.T,e)
 return (H/ids.size).numpy()
def error(W,Y,H):e=(W-Y).astype('f8');h=H.astype('f8');return float(((e@h)*e).sum()/((W.astype('f8')@h)*W).sum())
def cuant(ms,H):
 for m in ms:
  W=np.ascontiguousarray(w[m+'.weight'].numpy());Y,O,_=K.cuantiza(W,b,H=H);r=ref['0.'+m];a=float(np.square(W-Y,dtype='f8').sum()/np.square(W,dtype='f8').sum());c=error(W,Y,H)
  print(b,m,'simple %.8f (json %.8f, %+.3f%%) ponderado %.4e (json %.4e, %+.3f%%)'%(a,r[0],100*(a/r[0]-1),c,r[1],100*(c/r[1]-1)),t(),'s',flush=True);w[m+'.weight']=torch.from_numpy(Y)
eq=lambda y:P.norma(y,w['input_layernorm.weight'])
H=gram(eq,896);np.save(TMP+'H0_qkv.npy',H);wo=dict(w)
Hoo=gram(lambda y:P.ent_o(eq(y),wo),896);np.save(TMP+'H0_o_orig.npy',Hoo)
cuant(['self_attn.q_proj','self_attn.k_proj','self_attn.v_proj'],H)
H=gram(lambda y:P.ent_o(eq(y),w),896);np.save(TMP+f'H0_o_{b}.npy',H);cuant(['self_attn.o_proj'],H)
for j in range(0,250,5):x[j:j+5]+=P.ent_o(eq(x[j:j+5]),w)@w['self_attn.o_proj.weight'].T
em=lambda y:P.norma(y,w['post_attention_layernorm.weight'])
H=gram(em,896);np.save(TMP+f'H0_mlp_{b}.npy',H);cuant(['mlp.gate_proj','mlp.up_proj'],H)
if not solo:
 H=gram(lambda y:P.ent_down(em(y),w),4864);d=np.diag(H);print('down: diag max/mediana %.1f, media/mediana %.1f'%(d.max()/np.median(d),d.mean()/np.median(d)),t(),'s',flush=True);cuant(['mlp.down_proj'],H)

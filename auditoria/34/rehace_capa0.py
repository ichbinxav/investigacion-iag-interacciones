"""Rehace q,k,v de la capa 0 de comps3, comps4 y rot4 desde los pesos y las 250x2048 fichas (su Hessiana solo depende del vocabulario) y compara con resultados/*.json."""
import sys,time,pathlib;T0=time.time();sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from escala_corta import *
import os;FH=sys.argv[1]+'/H0_qkv.npy';BR=sys.argv[2].split(',') if len(sys.argv)>2 else []
if os.path.exists(FH):H=np.load(FH)
else:
 ids=np.load(R/'exl3_05B/ids_cal.npy');u,c=np.unique(ids,return_counts=True);E=crudo('model.embed_tokens.weight');g=peso('model.layers.0.input_layernorm.weight');H=np.zeros((896,896),'f4')
 for a in range(0,len(u),8192):
  x=bf(E[u[a:a+8192]]);x=x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)*g*np.sqrt(c[a:a+8192],dtype='f4')[:,None];H+=x.T@x
 H=(H/ids.size).astype('f4');np.save(sys.argv[1]+'/H0_qkv.npy',H);print('fichas distintas',len(u),'H',round(time.time()-T0,1),flush=True)
T0r={b:np.ascontiguousarray(np.load(R/'compensacion_05B/estados64/tablas0.npz')[f'rot{b}'],'f') for b in(4,)}
for br in BR:
 J=json.load(open(R/f'exl3_05B/resultados/{br}.json'))['err'];b=int(br[-1])
 for q in(sys.argv[3] if len(sys.argv)>3 else 'qkv'):
  n=f'self_attn.{q}_proj';W=peso(f'model.layers.0.{n}.weight');Y,O,_=K.cuantiza(W,b,H=H) if br!='rot4' else K.cuantiza(W,b,H=H,v=0,T=T0r[4]);r=J['0.'+n];a,p=simple(W,Y),comp.error(W,Y,H);print(br,n,'simple %.6f (guardado %.6f, %+.2f %%) ponderado %.4e (%.4e, %+.2f %%)'%(a,r[0],100*(a/r[0]-1),p,r[1],100*(p/r[1]-1)),round(time.time()-T0,1),flush=True)

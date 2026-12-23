"Rehace en CPU la capa 0 (q,k,v: su entrada no depende de nada cuantizado) y compara con lo guardado en resultados/*.json"
import sys,time,json;T0=time.time();import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import numpy as np,comp,weights
R=sys.argv[1]+'/compensacion_05B/';st=weights.ST(weights.BASE);ids=np.load(R+'ids_cal.npy')[:128,:-1].astype(int)
e=st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];E=st.mm[st.off+a:st.off+z].view('u2').reshape(e['shape']);n1=st.get('model.layers.0.input_layernorm.weight')
H=np.zeros((896,896))
for r in ids:
 x=(E[r].astype('u4')<<16).view('f4').astype('f8');x=x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)*n1;H+=x.T@x
H/=128*512;dg=np.diag(H).copy();print('H',round(time.time()-T0,1),flush=True)
OPC=dict(codec=dict(d=1),comp=dict(d=1,H=1),codecq=dict(d=1,regla='optima'),compn=dict(H=1),gptq=dict(H=1,modo='escalar',mse=True),rtn=dict(modo='escalar',mse=True));mx=0
for m in('q','k','v'):
 n=f'self_attn.{m}_proj';W=np.ascontiguousarray(st.get(f'model.layers.0.{n}.weight'),'f')
 for t,o in OPC.items():
  for b in(2,3,4):
   if t=='rtn' and b==2 or t=='gptq' and b==2:continue
   k={q:v for q,v in o.items() if q not in 'dH'};Y,O,s=comp.cuantiza(W,b,H=H if 'H' in o else None,diagH=dg if 'd' in o else None,**k);g=json.load(open(R+f'resultados/{t}{b}.json'))['err']['0.'+n]
   p=float(np.square(W-Y).sum()/np.square(W).sum());h=comp.error(W,Y,H);D=[p/g[0]-1]+([h/g[1]-1] if g[1] else []);mx=max(mx,*map(abs,D));print(m,t+str(b),'plano %.5f'%p,'ponderado %.6f'%h,'dif rel con lo guardado',['%.1e'%q for q in D],flush=True)
print('MAX dif rel',mx,round(time.time()-T0,1))

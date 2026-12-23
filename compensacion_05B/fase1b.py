"""Fase 1b: regla de la escala por columna, con y sin compensacion."""
import sys,json,warnings;warnings.filterwarnings('ignore');R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/';sys.path.insert(0,R+'lib');sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import numpy as np,comp,weights
st=weights.ST(weights.BASE);F=open(R+'fase1b.jsonl','w')
for i,m in((0,'self_attn.o_proj'),(12,'self_attn.q_proj'),(6,'mlp.up_proj')):
 n=f'model.layers.{i}.{m}';W=np.ascontiguousarray(st.get(n+'.weight'),'f');Hc=np.load(f'{R}capt/{i}_{m}_cal.npy');Hr=np.load(f'{R}capt/{i}_{m}_res.npy');dg=np.diag(Hc)
 for b in(2,3,4):
  r={}
  for nom,H in(('codec',None),('comp',Hc)):
   for regla in('actual','cuarta','optima','ninguna'):r[nom+' '+regla]=comp.error(W,comp.cuantiza(W,b,H=H,diagH=None if regla=='ninguna' else dg,regla=regla)[0],Hr)
  F.write(json.dumps(dict(matriz=n,b=b,**r))+'\n');F.flush();print(n[13:],b,{k:round(v,5) for k,v in r.items()},flush=True)

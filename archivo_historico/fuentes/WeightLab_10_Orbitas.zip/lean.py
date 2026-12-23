"""Smaller working set on the same fit. Avoid a simultaneous copy of both MLP outputs."""
import runfast as rb
import blocks as b
from blocks import *
def pre(k,a):
 p=out/(k+'.e8')
 if p.exists():return
 t=time.monotonic()
 w=wsource(k)
 tries=rb.fastencode(k,a[0,:M],w,p)
 print('pre',k,tries,p.stat().st_size,round(p.stat().st_size*8/w.size,4),round(time.monotonic()-t,2),flush=True)
def lean(x,l):
 k=f'model.layers.{l}.'
 a=norm(x,b.tw[k+'input_layernorm.weight'],1e-6)
 q,h,v=[linear(k+'self_attn.'+p+'_proj',a) for p in 'qkv']
 y=attention(q,h,v,cfg,B*len(x),T).reshape(len(x),N,D)
 del a,q,h,v
 x=x+linear(k+'self_attn.o_proj',y)
 del y
 a=norm(x,b.tw[k+'post_attention_layernorm.weight'],1e-6)
 g=k+'mlp.gate_proj';h=k+'mlp.up_proj';d=k+'mlp.down_proj'
 pre(g,a);pre(h,a)
 # Teacher MLP only for fitting the down matrix.
 def teacher(x,k):
  return x@wsource(k)
 t=time.monotonic()
 z=teacher(a[0],g);z*=expit(z);z*=teacher(a[0],h)
 pre(d,z[None])
 x[0]+=teacher(z,d)
 del z
 # Student MLP. Write the gate once. Up is multiplied in by row chunks.
 a=a[1:].reshape(-1,D)
 w=decode(out/(g+'.e8'))
 u=a@w
 del w
 w=decode(out/(h+'.e8'))
 for j in range(0,len(a),320):
  sl=slice(j,j+320);u[sl]*=expit(u[sl]);u[sl]*=a[sl]@w
 del a,w
 x[1:].reshape(-1,D)[:]+=u@decode(out/(d+'.e8'))
 print('ffn',l,round(time.monotonic()-t,2),flush=True)
 return x
if __name__=='__main__':
 b.encode=rb.fastencode;b.block=lean
 b.train('--clean' in sys.argv)

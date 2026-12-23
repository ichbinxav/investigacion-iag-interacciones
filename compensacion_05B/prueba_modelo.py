import sys,time;sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib')
import torch,numpy as np,modelo as M;torch.set_num_threads(3)
from transformers import AutoModelForCausalLM
ids=M.ids_de('cal',8,512)[:4,:257];p=M.Pesos();c=M.Cabeza(p);x=c.entra(ids[:,:-1]);t=time.time()
for i in range(M.NL):x=M.paso(x,p.capa(i))
a=c.nll(x,ids[:,1:]);print('mio',a,time.time()-t);del c
m=AutoModelForCausalLM.from_pretrained(str(M.CAM/'model'),local_files_only=True,dtype=torch.float32).eval()
print('HF ',np.array([float(torch.nn.functional.cross_entropy(m(torch.tensor(i[None,:-1]),use_cache=False).logits[0],torch.tensor(i[1:]))) for i in ids]))
d=M.ids_de('dev',0,256,todo=True);print('dev ventanas de 256:',d.shape,'a partir de la 152:',len(d)-152)
q=M.ids_de('dev',152,256);print('prefijo igual:',(q==d[:152]).all())
import collections
for k in('base','gptq','awq'):
 st=M.Pesos(k).st;g=collections.Counter()
 for n in st.keys():
  a,b=st.h[n]['data_offsets'];t='vocab' if 'embed' in n else 'lm_head' if 'lm_head' in n else 'norma/sesgo' if 'norm' in n or n.endswith('bias') else 'internas'
  g[t]+=b-a;g[t+':'+st.h[n]['dtype']]+=1
 print(k,dict(g))
for k in('gptq','awq'):
 P=M.Pesos(k)
 for n in('model.embed_tokens.weight','model.norm.weight','model.layers.5.input_layernorm.weight','model.layers.5.post_attention_layernorm.weight','model.layers.5.self_attn.q_proj.bias'):
  print(k,n,'dif max con base',float((P.crudo(n)-p.crudo(n)).abs().max()))

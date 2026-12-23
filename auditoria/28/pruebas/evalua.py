"""KL frente al original y NLL por ventana, en la particion test (128 ventanas de 256), de los pesos que dejo cada ejecucion."""
import sys,json,torch,numpy as np
from pathlib import Path
from transformers import AutoModelForCausalLM
T=Path(__file__).resolve().parent;F=torch.nn.functional;torch.set_num_threads(1);torch.set_grad_enabled(False);mo=sys.argv[1];nv=64
m=AutoModelForCausalLM.from_pretrained(mo,local_files_only=True,dtype=torch.float32).eval()
x=torch.tensor(np.frombuffer(json.loads(open(T/'mini/data/test.jsonl').readline())['text'].encode('latin1')[:nv*257],'u1').astype('i8').reshape(nv,257))
def lp():return torch.cat([F.log_softmax(m(b[:,:-1]).logits,-1) for b in x.split(16)])
def nll(l):return -l.gather(-1,x[:,1:,None])[...,0].mean(1).numpy()
b=lp();n0=nll(b);out={'original':n0.tolist()};print('original nll %.5f'%n0.mean())
for d in sys.argv[2:]:
 d=Path(d);m.load_state_dict(torch.load(d/'reconstruido.pt'));l=lp();n=nll(l);k=(b.exp()*(b-l)).sum(-1).mean(1).numpy()
 rec=json.load(open(d/'records.json'));B={}
 for a,_,s in rec:
  if a.startswith('weight:'):q=a.split(':')[1];q='emb' if 'embed' in q else 'head' if 'lm_head' in q else 'attn' if 'attn' in q else 'mlp';B.setdefault(q,[]).append(s)
 pw=lambda q:128*128 if q!='mlp' else None
 (d/'kl.json').write_text(json.dumps({'kl':k.tolist(),'nll':n.tolist()}));print(d.name,'KL %.5f  NLL %+.5f'%(k.mean(),n.mean()-n0.mean()),{q:sum(v) for q,v in B.items()})

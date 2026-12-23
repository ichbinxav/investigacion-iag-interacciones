"""Dano real de cuantizar cada tensor solo (2 bits, codec WL22 + diag) frente a la prioridad que le da cada regla de reparto.
Prioridad de un tensor = suma sobre sus pesos de la energia media de tesela (error esperado proporcional a la energia)."""
import sys,json,torch,numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent;sys.path.insert(0,str(T/'out/WeightLab_22_UNIFIED'))
from codec import encode
from transformers import AutoModelForCausalLM
F=torch.nn.functional;torch.set_num_threads(1);mo=sys.argv[1]
m=AutoModelForCausalLM.from_pretrained(mo,local_files_only=True,dtype=torch.float32).eval();m.requires_grad_(False)
def ids(s,n,L):return torch.tensor(np.frombuffer(json.loads(open(T/f'mini/data/{s}.jsonl').readline())['text'].encode('latin1')[:n*(L+1)],'u1').astype('i8').reshape(n,L+1))
cal=ids('cal',12,128);dev=ids('dev',24,256)
P={n:p for n,p in m.named_parameters() if p.ndim==2};S={};G={};mods=dict(m.named_modules());E='model.embed_tokens.weight'
fase=[0]
def hk(n):
 def f(mod,i,o):
  if fase[0]:S[n]=S.get(n,0)+i[0].reshape(-1,i[0].shape[-1]).square().mean(0)/12
  else:o.register_hook(lambda g:G.__setitem__(n,G.get(n,0)+g.reshape(-1,g.shape[-1]).square().sum(0)))
 return f
H=[mods[n[:-7]].register_forward_hook(hk(n)) for n in P if n!=E]
nc=int(sys.argv[2]) if len(sys.argv)>2 else 4
for x in cal[:nc]:
 with torch.enable_grad():
  e=m.get_input_embeddings()(x[None,:-1]).detach().requires_grad_(True);F.cross_entropy(m(inputs_embeds=e).logits[0],x[1:]).backward();G[E]=G.get(E,0)+e.grad[0].square().sum(0)
fase[0]=1
with torch.no_grad():
 for x in cal:m(x[None,:-1])
for h in H:h.remove()
fr=np.bincount(cal[:,:-1].numpy().ravel(),minlength=256)/cal[:,:-1].numel()
@torch.no_grad()
def lp():return F.log_softmax(m(dev[:,:-1]).logits,-1)
b=lp();nll=lambda l:-l.gather(-1,dev[:,1:,None]).mean().item();b0=nll(b);R=[]
for n,p in P.items():
 w=p.data.clone();x=w.numpy();s=np.ones(x.shape[1],'f')
 if n in S:s=np.sqrt(S[n].numpy()+1e-12);s=np.clip(s/np.median(s),.25,4).astype('f2').astype('f')
 y=encode(np.ascontiguousarray(x*s),2,True,3)[0]/s;p.data=torch.from_numpy(y.astype('f'));l=lp();p.data=w
 e2=(x-y)**2;g=G[n].numpy()
 act=S[n].numpy() if n in S else np.ones(x.shape[1])
 mio=float((e2*act*g[:,None]).sum()) if n!=E else float((e2*fr[:,None]*g).sum())
 orig_off=float(((x*s)**2).sum());gr=g/g.mean()
 orig_on=float(((x*s)**2*gr[:,None]).sum()) if n!=E else orig_off
 R.append(dict(n=n,peso=x.size,kl=float((b.exp()*(b-l)).sum(-1).mean()),dnll=nll(l)-b0,off=orig_off,on=orig_on,comun=mio,soloact=float((e2*act).sum())))
from scipy.stats import spearmanr
kl=np.array([r['kl'] for r in R]);pw=np.array([r['peso'] for r in R])
print('NLL base',round(b0,4),'tensores',len(R))
for k in('off','on','soloact','comun'):
 v=np.array([r[k] for r in R]);print(f'{k:8s} Spearman por tensor {spearmanr(v,kl)[0]:+.3f} | por peso {spearmanr(v/pw,kl/pw)[0]:+.3f} | Pearson log por peso {np.corrcoef(np.log(v/pw),np.log(kl/pw))[0,1]:+.3f}')
for r in sorted(R,key=lambda r:-r['kl']/r['peso'])[:10]:print(r['n'],*(f"{k}={r[k]/r['peso']*1e6:.3g}" for k in('kl','off','on','comun')))
json.dump(R,open(sys.argv[3] if len(sys.argv)>3 else 'dano.json','w'))

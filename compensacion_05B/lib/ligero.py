"""Pasadas en MPS con todos los tensores por debajo de 10 MB (evita la reserva de 1 GB de PyTorch). Misma aritmetica que modelo.py."""
import torch,numpy as np,torch.nn.functional as F,modelo as M
dev='mps';MIT=2432;GR='mlp.gate_proj';UP='mlp.up_proj';DN='mlp.down_proj'
def _e(st):e=st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];return st.mm[st.off+a:st.off+z].view('i2').reshape(e['shape']),(torch.bfloat16 if e['dtype']=='BF16' else torch.float16)
def embebe(p,ids):
 "Lista de lotes de 512 fichas, ya en la GPU"
 T,dt=_e(p.st);k=max(1,512//ids.shape[1]);return [torch.from_numpy(np.array(T[ids[j:j+k]])).view(dt).float().to(dev) for j in range(0,len(ids),k)]
def vocab(p):T,dt=_e(p.st);return [torch.from_numpy(np.array(T[k:k+2374])).view(dt).to(dev) for k in range(0,len(T),2374)]
def sube(m,W):
 "Matriz -> piezas en la GPU"
 W=torch.as_tensor(W)
 return [W[:MIT].to(dev),W[MIT:].to(dev)] if m in(GR,UP) else [W[:,:MIT].contiguous().to(dev),W[:,MIT:].contiguous().to(dev)] if m==DN else W.to(dev)
def capa(d):return {k:sube(k,v) for k,v in d.items()}
def e_down(h,w):return torch.cat([F.silu(F.linear(h,g))*F.linear(h,u) for g,u in zip(w[GR],w[UP])],-1)
def s_down(x,z,w):return x+F.linear(z[...,:MIT],w[DN][0])+F.linear(z[...,MIT:],w[DN][1])
def med(x,w):return M.s_o(x,M.e_o(M.e_qkv(x,w),w),w)
def mlp(x,w):return s_down(x,e_down(M.e_mlp(x,w),w),w)
def recorre(x,f):
 for j in range(len(x)):
  x[j]=f(x[j])
  if j%16==15:torch.mps.synchronize()
 torch.mps.synchronize()
class Gram:
 def __init__(s,n,diag=False):s.n=n;s.diag=diag;s.H=[torch.zeros(n,device=dev)] if diag else [torch.zeros(min(512,n-a),n,device=dev) for a in range(0,n,512)]
 def suma(s,e):
  e=e.reshape(-1,s.n)
  if s.diag:s.H[0]+=e.square().sum(0)
  else:
   for i,h in enumerate(s.H):h.addmm_(e[:,i*512:i*512+512].T,e)
 def saca(s,t):
  H=np.empty((s.n,)if s.diag else (s.n,s.n),'f')
  if s.diag:H[:]=(s.H[0]/t).cpu().numpy()
  else:
   for i,h in enumerate(s.H):H[i*512:i*512+512]=(h/t).cpu().numpy()
  s.H=None;torch.mps.empty_cache();assert np.isfinite(H).all();return H
def nll(x,y,E,norma):
 "x: lista de lotes (B,T,D); y: (N,T). Perdida media por ventana."
 T=x[0].shape[1];q=torch.as_tensor(y).reshape(-1);n=[a.shape[0]*T for a in x];ini=np.cumsum([0]+n);H=[M.rms(a,norma).reshape(-1,M.D) for a in x]
 mx=[None]*len(H);t=[torch.zeros(k,device=dev) for k in n]
 for k,e in enumerate(E):
  e=e.float().T
  for i,h in enumerate(H):
   l=h@e;m=torch.logsumexp(l,1);mx[i]=m if mx[i] is None else torch.logaddexp(mx[i],m);z=q[ini[i]:ini[i+1]];s=((z//2374)==k).nonzero()[:,0]
   if len(s):t[i][s.to(dev)]=l[s.to(dev),(z[s]-k*2374).to(dev)]
  torch.mps.synchronize()
 return torch.cat([(a-b).cpu() for a,b in zip(mx,t)]).double().reshape(-1,T).mean(1).numpy()

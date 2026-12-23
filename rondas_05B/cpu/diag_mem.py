import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
import torch, gc
from magro import memoria
from safetensors import safe_open
torch.set_grad_enabled(False)
f='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
def di(e):
    m=memoria(); print(f'{e:34s} huella {m:.3f} asignada {torch.mps.current_allocated_memory()/1e9:.3f} driver {torch.mps.driver_allocated_memory()/1e9:.3f}',flush=True)
    if m>1.5: print('tope: paro'); sys.exit(0)
di('inicio'); x=torch.zeros(8,device='mps'); di('mps abierto'); T={}
with safe_open(f,framework='pt') as st:
    ns=[n for n in st.keys() if 'layers.' in n and 'mlp' in n]
    for j,n in enumerate(ns[:12]): T[n]=st.get_tensor(n).to('mps')
    di('12 MLP directas'); torch.mps.synchronize(); di('sincronizado'); torch.mps.empty_cache(); di('cache vacia')
di('archivo cerrado'); T.clear(); gc.collect(); torch.mps.empty_cache(); di('liberado')
with safe_open(f,framework='pt') as st:
    for n in ns[:12]:
        h=st.get_tensor(n); w=torch.empty(h.shape,dtype=h.dtype,device='mps'); w.copy_(h.clone()); torch.mps.synchronize(); T[n]=w; del h
    di('12 MLP con clon y sincronia'); torch.mps.empty_cache(); di('cache vacia')
w=T[ns[0]]
for k in range(30):
    for i in range(0,w.shape[0],128): w[i:i+128].copy_(torch.zeros(min(128,w.shape[0]-i),w.shape[1],dtype=torch.bfloat16).to('mps'))
di('30 reescrituras sin sincronia'); torch.mps.synchronize(); torch.mps.empty_cache(); di('sincronia y cache vacia')

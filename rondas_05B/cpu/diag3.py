import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
def di(e):
    m=memoria(); print(f'{e:30s} huella {m:.3f} asignada {torch.mps.current_allocated_memory()/1e9:.3f} driver {torch.mps.driver_allocated_memory()/1e9:.3f}',flush=True)
    if m>1.5: print('tope: paro'); sys.exit(0)
P=Plan(W/'mps'); B=Banco(P,W/'cpu/diag3.jsonl'); di('modelo'); 
for r in range(4): t=time.time(); v=B.eval(B.V['viejas'][:8]); print(v.mean(),round(time.time()-t,2),'s'); di('eval 8')
t=time.time(); n='model.layers.5.mlp.up_proj.weight'; B.pon({n:P.partida[n]}); print(round(time.time()-t,2)); di('pon'); t=time.time(); B.pon({EMB:P.partida[EMB]}); print(round(time.time()-t,2)); di('pon tabla')

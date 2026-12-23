import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
import numpy as np, torch, time
from magro import memoria, carga
from comun import CAMP, W, Plan, Banco
def di(e):
    m=memoria(); print(f'{e:34s} huella {m:.3f} asignada {torch.mps.current_allocated_memory()/1e9:.3f} driver {torch.mps.driver_allocated_memory()/1e9:.3f}',flush=True)
    if m>1.5: print('tope: paro'); sys.exit(0)
di('importado'); P=Plan(W/'mps'); X=np.load(W/'ventanas.npz')['viejas'][:4]; di('plan')
B=Banco.__new__(Banco); m=carga(CAMP/'model','mps'); m.config.use_cache=False; di('modelo cargado'); torch.mps.synchronize(); torch.mps.empty_cache(); di('sincronizado y vacio')
x=torch.from_numpy(X).to('mps'); h=m.model(x[:,:-1],use_cache=False).last_hidden_state; torch.mps.synchronize(); di('estados ocultos')
for L in (64,):
  for j in range(4):
    t=time.time(); a=0.
    for k in range(0,256,L): a+=float(torch.nn.functional.cross_entropy(m.lm_head(h[j,k:k+L]).float(),x[j,1+k:1+L+k],reduction='sum'))
    di(f'ventana {j} L={L} {time.time()-t:.3f}s')
for r in range(4):
    t=time.time(); h=m.model(x[:,:-1],use_cache=False).last_hidden_state; torch.mps.synchronize(); a=time.time()-t
    for j in range(4):
        for k in range(0,256,64): float(torch.nn.functional.cross_entropy(m.lm_head(h[j,k:k+64]).float(),x[j,1+k:65+k],reduction='sum'))
    di(f'lote {r}: cuerpo {a:.3f} total {time.time()-t:.3f}s')

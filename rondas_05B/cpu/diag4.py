import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
P=Plan(W/'mps'); B=Banco(P,W/'cpu/diag4.jsonl'); X=B.V['viejas'][:16]; B.eval(X[:4])
def t(e,f):
    torch.mps.synchronize(); a=time.time(); v=f(); torch.mps.synchronize(); print(f'{e:26s} {time.time()-a:.2f} s  huella {memoria():.3f} {v}',flush=True)
    if memoria()>1.5: print('tope'); sys.exit(0)
def cuerpo(l):
    for a in range(0,16,l): B.m.model(torch.from_numpy(X[a:a+l]).to('mps')[:,:-1],use_cache=False).last_hidden_state; torch.mps.synchronize()
pass
for l,F in ((4,1024),(4,512),(4,1536),(4,2048)): t(f'completo {l} F={F}',lambda:B.eval(X,l,F).mean()); t(f'completo {l} F={F}',lambda:B.eval(X,l,F).mean())
g=P.g['L05.mlp']; base=P.partida; q=P.mueve(base,{'L05.mlp':1})
def cod(): fs=B.lanza(B.dif(base,q)); v=B.escribe(fs,True); return len(v)
t('sonda L05.mlp codificar',cod); t('sonda L05.mlp codificar',cod)

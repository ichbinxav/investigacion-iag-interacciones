import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
def di(e): print(f'{e:26s} huella {memoria():.3f} driver {torch.mps.driver_allocated_memory()/1e9:.3f}',flush=True)
di('inicio'); P=Plan(W/'mps'); di('plan'); B=Banco(P,W/'cpu/nada.jsonl'); di('modelo'); suelta(); di('suelta'); B.eval(B.V['viejas'][:4]); di('eval'); suelta(); di('suelta')
p={n:P.partida[n] for n in P.tes if 'layers.5.' in n or 'layers.6.' in n}; B.pon(p); di('pon 2 bloques')
d=[(n,i,R,3) for n in P.g['L07.mlp'] for i,R in P.tes[n]]; f=B.lanza(d); v=B.escribe(f,True); di('sonda escrita'); del f; di('sin futuros'); g=B.lanza(d); [x[1].result() for x in g]; di('siguiente preparada'); B.eval(B.V['viejas'][:4]); di('eval'); print(len(v),len(g)); del v,g; suelta(); di('fin')
X=B.V['viejas'][:16]
for F in (1024,1536,2048):
    for _ in range(2):
        torch.mps.synchronize(); t=time.time(); r=B.eval(X,4,F).mean(); print('F',F,round(time.time()-t,2),'s',r); di('eval16')
        if memoria()>1.5: sys.exit(0)
t=time.time()
for a in range(0,16,4): B.m(torch.from_numpy(X[a:a+4]).to('mps')[:,:-1]); torch.mps.synchronize()
print('solo cuerpo',round(time.time()-t,2))

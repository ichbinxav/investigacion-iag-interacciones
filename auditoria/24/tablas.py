"""Recalcula la tabla de RESULTADO.md desde rep_*.jsonl (solo lectura)."""
import json,sys,numpy as np
R=sys.argv[1]
for a in ('votos','selector','documentos'):
    L=[json.loads(l) for l in open(f'{R}/rep_{a}.jsonl')]; r=dict(votos=.01,selector=.02,documentos=.02)[a]
    L={o['s']:o for o in L}; L=[L[s] for s in sorted(L)]
    if len(sys.argv)>2: L=[o for o in L if o['s']<int(sys.argv[2])]
    n=np.array([1-o['ahorro'] for o in L]); t=np.array([o['tasa'] for o in L]); m=np.array([min(v[0] for v in o['rivales'].values()) for o in L]); q=n/m
    print(a,len(L),'nucleo incumple',(t>r).sum(),'| contra el mejor a posteriori: mediana %.3f gana %d empata %d pierde %d'%(np.median(q),(q<1).sum(),((q>=1)&(q<=1.03)).sum(),(q>1.03).sum()),'iguales',(abs(q-1)<1e-9).sum(), 'tipos',{k:sum(o['tipo']==k for o in L) for k in ('tabla','regla','referencia')})
    for k in L[0]['rivales']:
        c=np.array([o['rivales'][k][0] for o in L]); f=np.array([o['rivales'][k][1] for o in L]); print('   rival %-24s incumple %2d  coste medio %.4f (nucleo %.4f)  nucleo/rival mediana %.3f'%(k,(f>r).sum(),c.mean(),n.mean(),np.median(n/c)))
    ok=np.array([min([v[0] for v in o['rivales'].values() if v[1]<=r] or [1]) for o in L]); q=n/ok; print('   contra el mejor que cumple: mediana %.3f gana %d empata %d pierde %d'%(np.median(q),(q<1).sum(),((q>=1)&(q<=1.03)).sum(),(q>1.03).sum()))

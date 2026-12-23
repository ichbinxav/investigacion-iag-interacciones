import json,numpy as np,collections as C
T=json.load(open('todo.json')); ok=lambda f:sum(t[1] for t in f['tareas'])
R={tuple(x[:2]):x[3] for x in map(json.loads,open('rp_agente_planrival.jsonl'))}; rng=np.random.default_rng(8); I=rng.integers(0,60,(20000,60))
def ci(D): D=np.array(D,float); s=D[I].sum(1); return '%+.2f [%+.2f %+.2f]'%(100*D[:,0].sum()/D[:,1].sum(),*np.percentile(100*s[:,0]/s[:,1],[2.5,97.5]))
for nom,rep in (('con original',{}),('con con plan de ric en F1 F8 F10',R)):
    print(nom,ci([[sum(rep.get((v,k),ok(f))-ok(g) for k,(f,g) in enumerate(zip(T['con'][str(v)],T['ric'][str(v)]))),80] for v in range(60)]))
c=C.Counter()
for v in range(60):
    for f,g in zip(T['con'][str(v)],T['ric'][str(v)]): c[f['tipo']]+=ok(f)-ok(g)
print('ventaja en tareas por familia',dict(c),sum(c.values()))
for q in ('ajena',):
    W=[f for v in T['con'].values() for f in v if f['ajena']]; al=lambda f:{int(a) for a,x in f['informe'].items() if x=='ajena'}
    print('S2',sum(len(al(f)&set(f['acciones_ajenas'])) for f in W),sum(len(f['acciones_ajenas']) for f in W),sum(len(al(f)-set(f['acciones_ajenas'])) for f in W))
    W=[f for v in T['ric'].values() for f in v if f['ajena']]; print('S2 ric',sum(len(al(f)&set(f['acciones_ajenas'])) for f in W))
for e in ('con','sin_memoria','ric'): print('S4',e,[round(100*np.mean([ok(f)/8 for v in T[e].values() for f in v[a:b]]),2) for a,b in ((0,3),(7,10))])

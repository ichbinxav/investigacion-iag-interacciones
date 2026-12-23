import json,glob,re,numpy as np,collections as C
D=glob.glob('resultados/*.jsonl'); L=C.defaultdict(dict)
for p in D:
    e=p.split('/')[-1].split('__')[0]
    for l in open(p):
        d=json.loads(l); assert d['vida'] not in L[e]; L[e][d['vida']]=d
print({e:(len(v),{d['presupuesto'] for d in v.values()},{len(d['mundos']) for d in v.values()}) for e,v in L.items()}, sum(len(v) for v in L.values()))
print('errores',sum('error' in f for v in L.values() for d in v.values() for f in d['mundos']),'tareas!=8',sum(len(f['tareas'])!=8 for v in L.values() for d in v.values() for f in d['mundos']))
# mismos mundos y tareas para todos
ref={v:[(f['tipo'],f['acciones_ajenas'],f['eps'],[t[0] for t in f['tareas']],f['pred_tot'],f['pred_ajena'][2]) for f in d['mundos']] for v,d in L['con'].items()}
for e in L:
    if 'raras' in e: continue
    bad=sum(ref[v][k]!=(f['tipo'],f['acciones_ajenas'],f['eps'],[t[0] for t in f['tareas']],f['pred_tot'],f['pred_ajena'][2]) for v,d in L[e].items() for k,f in enumerate(d['mundos']))
    print(e,'mundos distintos a con:',bad,'usado',C.Counter(f['usado'] for d in L[e].values() for f in d['mundos']).most_common(3))
rng=np.random.default_rng(991)
def X(e,g,q=lambda f:True,nv=60):
    return np.array([np.sum([g(f) for f in L[e][v]['mundos'] if q(f)] or [(0,0)],0) for v in range(nv)],float)
ok=lambda f:(sum(t[1] for t in f['tareas']),8); al=lambda f:any(x=='ajena' for x in f['informe'].values()); pa=lambda f:(f['pred_ajena'][0],f['pred_ajena'][2])
def d(e1,e2,g=ok,q=lambda f:True,n=20000):
    a,b=X(e1,g,q),X(e2,g,q); I=rng.integers(0,60,(n,60)); s=lambda z:z[I].sum(1); A,B=s(a),s(b); m=A[:,1]>0; r=100*(A[m,0]/A[m,1]-B[m,0]/B[m,1]); return '%+.2f [%+.2f %+.2f]'%(100*(a[:,0].sum()/a[:,1].sum()-b[:,0].sum()/b[:,1].sum()),*np.percentile(r,[2.5,97.5]))
aj=lambda f:f['ajena']
for e in ('ric','mix','rsp','bos','tab','cat','azar','sin_memoria','sin_comprueba','sin_inventa','sin_elige','sin_reserva'): print(e,'tareas',d('con',e),'aj',d('con',e,ok,aj),'pred aj',d('con',e,pa,aj))
print('100',d('con100','ric100'),d('con100','mix100'))
print('sin_inventa-ric',d('sin_inventa','ric'),d('sin_inventa','ric',ok,aj),d('sin_inventa','ric',pa,aj))
for n,S in {'bib':{'F1','F2','F5','F8','F10','F12'},'tab2':{'F3','F7','F11'},'fuera':{'F4','F6','F9'}}.items():
    q=lambda f:f['tipo'] in S; print(n,[ (o,d('con',o,ok,q),d('con',o,pa,q)) for o in ('ric','mix','rsp')])
for r in ('conraras','ricraras','mixraras'): F=[f for x in L[r].values() for f in x['mundos']]; print(r,sum(map(al,F)),100*sum(ok(f)[0] for f in F)/(8*len(F)))
for e in ('con','ric','con100','ric100'): 
    c=[f['cpu'] for x in L[e].values() for f in x['mundos']]; ca=[f['cpu_aprender'] for x in L[e].values() for f in x['mundos']]; print(e,'cpu %.2f max %.1f aprender %.2f'%(np.mean(c),max(c),np.mean(ca)))
json.dump({e:{v:d['mundos'] for v,d in x.items()} for e,x in L.items()},open('/private/tmp/claude-501/s/112153617384/scratchpad/refutar_examen/todo.json','w'))

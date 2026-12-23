import json,glob,sys,collections as C,numpy as np
from scipy import stats
D='resultados/';L=C.defaultdict(dict)
for p in glob.glob(D+'*.jsonl'):
    e=p.split('/')[-1].split('__')[0]
    for l in open(p): d=json.loads(l); L[e][d['vida']]=d['mundos']
ok=lambda f:sum(t[1] for t in f['tareas']); al=lambda f:{int(a) for a,x in f['informe'].items() if x=='ajena'}; alf=lambda f:{int(a) for a,x in f['informe_final'].items() if x=='ajena'}
rng=np.random.default_rng(77)
def dif(a,b):
    d=np.array([sum(ok(f)-ok(g) for f,g in zip(L[a][v],L[b][v])) for v in range(60)]);t=np.array([sum(len(f['tareas']) for f in L[a][v]) for v in range(60)])
    I=rng.integers(0,60,(10000,60)); return 100*d.sum()/t.sum(),np.percentile(100*d[I].sum(1)/t[I].sum(1),[2.5,97.5]).round(2),stats.wilcoxon(d).pvalue
print('tareas por mundo',C.Counter(len(f['tareas']) for v in L['con'].values() for f in v))
# emparejamiento: mismas tareas (minimos) entre configuraciones
print('minimos iguales con/ric',all([t[0] for t in f['tareas']]==[t[0] for t in g['tareas']] for v in range(60) for f,g in zip(L['con'][v],L['ric'][v])))
for b in ('ric','mix','rsp','sin_inventa'): print('C3',b,dif('con',b))
for e in ('con','ric','mix','sin_inventa'):
    W=[f for v in L[e].values() for f in v]; A=[f for f in W if f['ajena']]; N=[f for f in W if not f['ajena']]
    print(e,'C1',sum(bool(al(f)) for f in A),'C2',sum(bool(al(f)) for f in N),'senala',sum(len(al(f)&set(f['acciones_ajenas'])) for f in A),'de',sum(len(f['acciones_ajenas']) for f in A),'normales mal',sum(len(al(f)-set(f['acciones_ajenas'])) for f in A),
     '| al FINAL C1',sum(bool(alf(f)) for f in A),'C2',sum(bool(alf(f)) for f in N),'cpu apr',np.mean([f['cpu_aprender'] for f in W]).round(2),'tot',np.mean([f['cpu'] for f in W]).round(2),'fallos ajenos',sum(8-ok(f) for f in A))
# generalizar a familias nuevas: la familia como unidad
fam=sorted({f['tipo'] for v in L['con'].values() for f in v if f['ajena']})
for b in ('ric','mix','rsp'):
    d=np.array([np.mean([100*(ok(f)-ok(g))/8 for v in range(60) for f,g in zip(L['con'][v],L[b][v]) if f['tipo']==t]) for t in fam])
    m,s=d.mean(),d.std(ddof=1)/12**.5; q=stats.t.ppf(.975,11); I=rng.integers(0,12,(10000,12)); print('familia como unidad vs',b,m.round(2),'t',(m-q*s).round(2),(m+q*s).round(2),'boot',np.percentile(d[I].mean(1),[2.5,97.5]).round(2),'wilcoxon p',stats.wilcoxon(d).pvalue.round(4),'dif por fam ordenadas',np.sort(d).round(1))
# ruido
for e in ('con','ric'):
    print(e,{ep:(round(100*np.mean([ok(f)/8 for v in L[e].values() for f in v if f['eps']==ep]),2)) for ep in (0,.05,.1,.15)})
for e in ('conraras','ricraras','mixraras'):
    W=[f for v in L[e].values() for f in v]; print(e,'alarma',sum(bool(al(f)) for f in W),'en accion correcta',sum(bool(al(f)&set(f['acciones_ajenas'])) for f in W),'falsa',sum(bool(al(f)-set(f['acciones_ajenas'])) for f in W),'por ruido',{ep:(sum(bool(al(f)) for f in W if f['eps']==ep),sum(f['eps']==ep for f in W)) for ep in (0,.05,.1,.15)},'pred ajena',round(100*sum(f['pred_ajena'][0] for f in W)/sum(f['pred_ajena'][2] for f in W),1))
for r in ('rp_2_0.5','rp_2_1.0','rp_agente_planrival'):
    R=[json.loads(l) for l in open(f'revision_examen/{r}.jsonl')]; print(r,len(R),C.Counter(x[2] for x in R))
    for t in sorted({x[2] for x in R}):
        Q=[x for x in R if x[2]==t]; z=lambda e:round(100*sum(ok(L[e][x[0]][x[1]]) for x in Q)/8/len(Q),1); pr=lambda e:round(100*sum(L[e][x[0]][x[1]]['pred_ajena'][0] for x in Q)/sum(L[e][x[0]][x[1]]['pred_ajena'][2] for x in Q),1)
        print('  ',t,len(Q),'variante',round(100*sum(x[3] for x in Q)/8/len(Q),1),'ric',z('ric'),'con',z('con'),'pred var',round(100*sum(x[4][0] for x in Q)/sum(x[4][2] for x in Q),1),'ric',pr('ric'),'con',pr('con'))
    S={(x[0],x[1]):x[3] for x in R}
    if r!='rp_agente_planrival':
        d=np.array([sum(ok(f)-S.get((v,k),ok(g)) for k,(f,g) in enumerate(zip(L['con'][v],L['ric'][v]))) for v in range(60)]);I=rng.integers(0,60,(10000,60)); print('  C3 con - ric reforzado',100*d.sum()/4800,np.percentile(d[I].sum(1)/48,[2.5,97.5]).round(2))

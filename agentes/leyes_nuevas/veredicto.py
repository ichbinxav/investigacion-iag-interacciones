"""Evalua los criterios del PREREGISTRO sobre examen/e_*.jsonl"""
import json,glob,numpy as np,collections as C
from scipy.stats import beta
D=[json.loads(l) for a in sorted(glob.glob('examen/e_*.jsonl')) for l in open(a)]; print('mundos',len(D),'semillas',len({d['s'] for d in D}))
def cp(k,n): return (0. if k==0 else beta.ppf(.025,k,n-k+1)),(1. if k==n else beta.ppf(.975,k+1,n-k))
def f(*t): return [d for d in D if d['tipo'] in t]
def dif(L,a,b):
    S=sorted({d['s'] for d in L}); v=np.array([np.mean([d['acc'][a]-d['acc'][b] for d in L if d['s']==s]) for s in S]); r=np.random.default_rng(5)
    q=np.percentile(v[r.integers(len(v),size=(10000,len(v)))].mean(1),[2.5,97.5]); return '%+.2f puntos [%+.2f, %+.2f]'%(100*v.mean(),*100*q)
M=['certificado','mdl_ampliado','residuo_permutado','mdl_completo','bondad_mdl','arbol','arbol_pasado','tabla_completa']
nul=f('cat','sinley','ruido_sesgado'); oc=f('oc_despl','oc_period','oc_leyes')
print('\nC1 falsas alarmas'); 
for m in M:
    k=sum(d['est'][m]!='catalogo' for d in nul); print('  %-18s %d/%d = %.2f %% IC95 [%.2f, %.2f]'%(m,k,len(nul),100*k/len(nul),*[100*x for x in cp(k,len(nul))]),{t:sum(d['est'][m]!='catalogo' for d in f(t)) for t in('cat','sinley','ruido_sesgado')})
print('  evidencia maxima en mundos nulos %.2f nats (umbral 4.61)'%max(d['ev'] for d in nul))
print('\nC2 variable oculta afirmada / cualquier alarma')
for m in M: k=sum(d['est'][m]=='oculta' for d in oc); print('  %-18s %.1f %% / %.1f %%'%(m,100*k/len(oc),100*np.mean([d['est'][m]!='catalogo' for d in oc])))
print('\nC3-C4 diferencia de acierto en ocultas, certificado menos rival')
for m in M[1:]+['solo_catalogo']: print('  %-18s'%m,dif(oc,'certificado',m),'| acierto rival %.3f'%np.mean([d['acc'][m] for d in oc]))
print('  acierto certificado %.3f'%np.mean([d['acc']['certificado'] for d in oc]))
fl=f('oc_despl','oc_leyes'); print('  tope realista (filtro con leyes verdaderas) en despl+leyes %.3f; certificado %.3f; mdl_ampliado %.3f; mdl_completo %.3f'%(np.mean([d['filtro'] for d in fl]),*[np.mean([d['acc'][m] for d in fl]) for m in('certificado','mdl_ampliado','mdl_completo')]))
print('\nPor n y ruido (oc_despl+oc_period+oc_leyes): % oculta certificado / mdl_completo ; acierto')
for n in(150,400,1000):
    for e in(.05,.15,.3):
        L=[d for d in oc if d['n']==n and d['eps']==e]; print('  n=%4d ruido=%.2f  %5.1f / %5.1f ; %.3f / %.3f'%(n,e,*[100*np.mean([d['est'][m]=='oculta' for d in L]) for m in('certificado','mdl_completo')],*[np.mean([d['acc'][m] for d in L]) for m in('certificado','mdl_completo')]))
print('\nRecuperacion por el certificado cuando dice oculta')
for t in('oc_despl','oc_period','oc_leyes','oc_empujada'):
    L=[d for d in f(t) if d['est']['certificado']=='oculta']; ex=np.mean([set(d['leyes'])==set(d['info']['leyes']) for d in L]); print('  %-12s %d mundos; juego de leyes exacto %.1f %%; valor oculto acertado %.1f %% de los pasos'%(t,len(L),100*ex,100*np.mean([d['H_ac'] for d in L if 'H_ac' in d])))
print('\nC5 variable oculta con memoria afirmada en falso')
for t in('obs_tabla','obs_puerta','oc_iid','trampa_suma4','trampa_retardo'): print('  %-15s'%t,{m:sum(d['est'][m]=='oculta' for d in f(t)) for m in M[:4]},'de',len(f(t)))

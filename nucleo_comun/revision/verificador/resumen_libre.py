import json, os, sys, numpy as np
from scipy.stats import t as T, binom
L={d['semilla']:d for d in map(json.loads,open('libre.jsonl'))}; L=[L[s] for s in range(20)]; J=20
c=np.array([(d['nucleo'] or d['nucleo_dicho'])[0] for d in L]); f=np.array([(d['nucleo'] or d['nucleo_dicho'])[1] for d in L])
print('núcleo',c.mean(),f.mean(),'>5%:',(f>.05).sum(),'reglas reproducidas',sum(d['nucleo'] is not None and abs(d['nucleo'][0]-d['nucleo_dicho'][0])<1e-9 and abs(d['nucleo'][1]-d['nucleo_dicho'][1])<1e-9 for d in L),'fuga',[d.get('subconjuntos_con_fuga') for d in L[:5]])
print('rivales iguales a lo dicho',sum(all(d['iguales_a_lo_dicho'].values()) for d in L))
for k in ('R2','R4','R5','R6','R7','R8'):
    for q in ('','_presup_nucleo'):
        a=np.array([d[k+q] for d in L]); d_=c-a[:,0]; e=T.ppf(.975,19)*np.sqrt(d_.var(ddof=1)*(1/J+397/1400)); print(k+q,'coste %.3f fallos %.4f >5%%: %d | núcleo-rival %.3f [%.2f, %.2f] núcleo gana %d/20'%(a[:,0].mean(),a[:,1].mean(),(a[:,1]>.05).sum(),d_.mean(),d_.mean()-e,d_.mean()+e,(d_<0).sum()))
print('P(>=27 fallos de 397 | riesgo 5%)',binom.sf(26,397,.05)); S={}
for l in open('sensores.jsonl'): d=json.loads(l); S[d['serie']]=d
print(len(S),{k:sum(d[k] for d in S.values()) for k in ('n','nucleo','siempre_mitad','adaptive_mio','minimo_mio','split2_csv','dorfman_csv')},'sin bike',sum(d['nucleo']-d['adaptive_mio'] for s,d in S.items() if s!='bike'),'mismas preguntas',sum(d['mismas_preguntas'] for d in S.values()),'fuga ok',all(z['misma_pregunta_en_la_primera_diferencia'] for d in S.values() for z in d['fuga']))

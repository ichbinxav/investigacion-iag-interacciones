import json, numpy as np
R=[json.loads(x) for x in open('examen.jsonl')]
for f in ('ventanas','prefijos','temas','azar'):
    P=[]
    for B in (4,8):
        Q=[x for x in R if x['familia']==f and x['B']==B]; m=lambda k: np.mean([x[k] for x in Q])
        P+= [x['plan']/min(x['voraz'],x['ordenar_cortar']) for x in Q]
        lec=np.mean([min(x['voraz'],x['ordenar_cortar'])-x['plan'] for x in Q]); ms=np.mean([x['ms_plan']-x['ms_voraz']-x['ms_cortar'] for x in Q])
        print(f,B,'lecturas menos que el mejor rival %.1f de %.0f; ms extra %.0f; ms por lectura para compensar %s'%(lec,m('sueltas'),ms,'%.1f'%(ms/lec) if lec>0 else 'nunca'), '| frente a sueltas: us por lectura %.0f; cortar %.0f'%(1e3*m('ms_plan')/(m('sueltas')-m('plan')),1e3*m('ms_cortar')/(m('sueltas')-m('ordenar_cortar'))))
    print(f,'media de la familia %.4f'%np.mean(P))

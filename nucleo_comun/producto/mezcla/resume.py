import json, numpy as np
R=[json.loads(l) for l in open('simulado.jsonl')]
for r in R:
    if r['tipo']!='coste': print({k:(round(v,4) if isinstance(v,float) else v) for k,v in r.items()})
for r in R:
    if r['tipo']=='coste':
        q=r['queda']; u=min(q[k] for k in('100','010','001')); print(r['a'],r['pob'],{k:round(v,3) for k,v in q.items()},'b',r['bits']['010'],r['bits']['111'],'choque %.2f vs_solo %.2f vs_LB %.2f suelo %s'%(r['choque'],q['111']/u,q['111']/q['110'],r['suelo'] and round(r['suelo'],3)))
D=[json.loads(l) for l in open('digitos.jsonl')]
for a in (0,4,16):
    d=[x for x in D if x['a']==a]; print('digitos a',a,'ref',np.mean([x['acierto_ref'] for x in d]))
    C={k:np.array([x['res'][k][0] for x in d]) for k in d[0]['res']}
    for k in C:
        f=np.array([x['res'][k][1] for x in d]); print(k,'coste %.3f [%.3f-%.3f] fallo %.4f max %.4f >3%%: %d'%(C[k].mean(),C[k].min(),C[k].max(),f.mean(),f.max(),(f>.03).sum()),'M',d[0]['res'][k][5],[x['res'][k][2:5] for x in d][:3])
    ch=C['111']/(C['100']*C['010']*C['001']); print('choque',ch.mean(),ch.min(),ch.max(),'/solo',(C['111']/np.minimum(np.minimum(C['100'],C['010']),C['001'])).mean(),'/LB',(C['111']/C['110']).mean(), (C['111']/C['110']).min(),(C['111']/C['110']).max())
    ap=np.array([x['apilado'] for x in d]); print('apilado',ap.mean(0),ap.max(0),(ap[:,1]>.03).sum())

import json,os
R='src/rama_interpretes/H75/'
def limpia(o):
    if isinstance(o,dict):return {k:limpia(v) for k,v in o.items() if not k.endswith('ns')}
    if isinstance(o,list):return [limpia(x) for x in o]
    return o
import collections
for a,b in [('rep/sp.json','final_sparse.json'),('rep/de.json','final_dense.json')]:
    if not os.path.exists(a):continue
    x,y=limpia(json.load(open(a)))['rows'],limpia(json.load(open(R+b)))['rows']
    ky={(r['q'],r['seed'],r['mode']):r for r in y};m=collections.defaultdict(list)
    for r in x:
        z=ky[r['q'],r['seed'],r['mode']];m[r['mode']].append((r['checkpoints'][-1]['queries'],z['checkpoints'][-1]['queries']))
        if z!=r:print('DIF',b,r['q'],r['seed'],r['mode'],[(k,r[k],z[k]) for k in r if r[k]!=z[k] and k!='checkpoints'],[(i,k,c[k],e[k]) for i,(c,e) in enumerate(zip(r['checkpoints'],z['checkpoints'])) for k in c if c[k]!=e[k]][:6])
    for k,v in m.items():print(b,k,'mio',sum(p for p,_ in v)/len(v),'publicado',sum(p for _,p in v)/len(v))
    # consultas y cobertura por etapa, publicadas
    for md in ('lazy_symbolic','refine_plus','passive'):
        rr=[r for r in y if r['mode']==md]
        print(md,[(5*0+[0,10,20,30,40][i],round(sum(r['checkpoints'][i]['queries'] for r in rr)/len(rr),2),round(sum(r['checkpoints'][i]['success'] for r in rr)/len(rr)/.6,1)) for i in range(5)])
    import random
    g=collections.defaultdict(dict)
    for r in y:g[r['q'],r['seed']][r['mode']]=r['checkpoints'][-1]['queries']
    D=[v['refine_plus']-v['lazy_symbolic'] for v in g.values()];r=random.Random(1);B=sorted(sum(r.choices(D,k=len(D)))/len(D) for _ in range(10000))
    print('refine_plus-lazy, publicado:',sum(D)/len(D),B[249],B[9749],'gana lazy',sum(d>0 for d in D),'empate',sum(d==0 for d in D),'pierde',sum(d<0 for d in D))

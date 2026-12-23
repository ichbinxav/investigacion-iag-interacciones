import json,random,sys
rng=random.Random(5)
R=[r for f in ('e1_0.json','e1_1.json') for r in json.load(open(f))]
for n in ('cold','grande'):
    for k in (0,1,2,4,8,16,32):
        ok=sum(r['m'][n]['ok'] for r in R);fa=sum((not r['m'][n]['ok']) and (not r['m'][n]['abst']) and r['m'][n]['azar']>k for r in R)
        cost=sum(r['m'][n]['q']+(0 if r['m'][n]['abst'] else k if r['m'][n]['ok'] else min(k,r['m'][n]['azar'])) for r in R)/len(R)
        print('E1',n,'k',k,'falsos',fa,'de',ok+fa,'aceptados = %.1f %%'%(100*fa/(ok+fa)),'falsos/todas %.1f %%'%(100*fa/len(R)),'lecturas medias %.1f'%cost)
E2=[r for k in ('random','modular','pattern') for r in json.load(open(f'e2_{k}.json')) if r['o']=='X0'];w={}
for r in E2:
    v=w.setdefault((r['kind'],r['w']),{'reuso_L':0,'reuso_acum':0,'reuso_arbol':0,'frio_L':0,'frio_arbol':0})
    if r['reg']=='base':v['reuso_L']+=r['m']['frio_L'][0];v['reuso_acum']+=r['m']['frio_arbol'][0];v['reuso_arbol']+=r['m']['frio_arbol'][0]
    else:
        for m in v:v[m]+=r['m'][m][0]
v=list(w.values())
for a,b in (('reuso_L','frio_L'),('reuso_L','frio_arbol'),('reuso_acum','frio_arbol'),('reuso_arbol','frio_arbol')):
    f=lambda z:100*(1-sum(x[a] for x in z)/sum(x[b] for x in z));q=sorted(f(rng.choices(v,k=len(v))) for _ in range(2000));print('E2 total por mundo, docente exacto: ahorro de',a,'frente a',b,'%.1f [%.1f; %.1f]'%(f(v),q[50],q[-51]))

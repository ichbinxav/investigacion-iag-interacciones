import json,sys,random
rows=[r for f in sys.argv[1:] for r in json.load(open(f))];rng=random.Random(5)
M=['frio_L','reuso_L','frio_arbol','reuso_arbol','reuso_acum'];mean=lambda v:sum(v)/len(v)
def boot(rs,fn):
    w={}
    for r in rs:w.setdefault((r['kind'],r['w']),[]).append(r)
    v=list(w.values());a=sorted(fn([x for g in rng.choices(v,k=len(v)) for x in g]) for _ in range(2000));return '%.1f [%.1f; %.1f]'%(fn(rs),a[50],a[-51])
for fam in (['random','modular','pattern'],['cerradura']):
    for reg in ('related','shifted'):
        print('==',fam,reg)
        for o in dict.fromkeys(r['o'] for r in rows):
            rs=[r for r in rows if r['o']==o and r['reg']==reg and r['kind'] in fam]
            if not rs:continue
            sv=lambda a,b:boot(rs,lambda z:100*(1-sum(x['m'][a][0] for x in z)/sum(x['m'][b][0] for x in z)))
            print(o,len(rs),'| pertenencias',{m:round(mean([r['m'][m][0] for r in rs]),1) for m in M},'| falsos%',{m:round(100*mean([not r['m'][m][2] for r in rs]),1) for m in M},'| aciertos directos%',{m:round(100*mean([r['m'][m][3] for r in rs])) for m in M[1::2]+M[4:]})
            print('    ahorro% reuso_L/frio_L',sv('reuso_L','frio_L'),' reuso_L/frio_arbol',sv('reuso_L','frio_arbol'),' reuso_acum/frio_arbol',sv('reuso_acum','frio_arbol'),' acum/reuso_L',sv('reuso_acum','reuso_L'))
for o in ('X0','W1'):
    rs=[r for r in rows if r['o']==o and r['kind']!='cerradura'];n=len({(r['kind'],r['w']) for r in rs})
    b={k:sum(r['m'][k][0] for r in rs if r['reg']=='base')/n for k in ('frio_L','frio_arbol')}
    tot={m:sum(r['m'][m][0] for r in rs if r['reg']!='base')/n+(b['frio_L'] if m=='reuso_L' else b['frio_arbol'] if m in('reuso_arbol','reuso_acum') else 0) for m in M}
    print('TOTAL por mundo (6 tareas, base cargada a los reutilizadores)',o,{k:round(v,1) for k,v in tot.items()})

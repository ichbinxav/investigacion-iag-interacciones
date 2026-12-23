import json,sys,random
rows=[r for f in sys.argv[1:] for r in json.load(open(f))]
rng=random.Random(5)
def ci(fn,rs):
    w={}
    for r in rs:w.setdefault((r['kind'],r['seed']),[]).append(r)
    v=list(w.values());a=[]
    for _ in range(2000):
        s=[x for g in rng.choices(v,k=len(v)) for x in g];a.append(fn(s))
    a.sort();return '%.1f [%.1f; %.1f]'%(fn(rs),a[50],a[-51])
print('tareas',len(rows),'en union',sum(r['inu'] for r in rows),'en grande',sum(r['inbig'] for r in rows))
for name in ('cold','challenge','random','grande'):
    inn=[r for r in rows if r['inbig' if name=='grande' else 'inu']];outn=[r for r in rows if r not in inn]
    f=lambda rs:100*sum(not r['m'][name]['ok'] and not r['m'][name]['abst'] for r in rs)/len(rs)
    print(name,'dentro',len(inn),'falsos% dentro',round(f(inn),2),'| fuera',len(outn),'falsos% fuera',ci(f,outn),'| falsos% todas',ci(f,rows),'| acierto% todas',round(100*sum(r['m'][name]['ok'] for r in rows)/len(rows),1),'consultas',round(sum(r['m'][name]['q'] for r in rows)/len(rows),2))
    wr=[r['m'][name] for r in outn if not r['m'][name]['abst']]
    dd=sorted(100*m['dif']/m['resto'] for m in wr);print('   discrepancia % de entradas: mediana',round(dd[len(dd)//2],1),'p5',round(dd[len(dd)//20],1),'min',round(dd[0],1))
    for o in ('azar','div','indice'):
        print('  ',o,end=' ')
        for k in (1,2,4,8,16,32):
            g=lambda rs:100*sum((not r['m'][name]['abst']) and not r['m'][name]['ok'] and r['m'][name][o]>k for r in rs)/len(rs)
            print('k%d:'%k,ci(g,outn) if k in(8,16) else round(g(outn),1),end='  ')
        print()

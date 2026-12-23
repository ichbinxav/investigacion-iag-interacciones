import json,glob,random,collections,sys,pickle
D='revision_examen/'
L={}
for p in glob.glob('resultados/*.jsonl'):
    e=p.split('/')[-1].split('__')[0]
    if e in('con','ric','mix','rsp','sin_inventa'):
        for l in open(p): d=json.loads(l); L.setdefault(e,{})[d['vida']]=d['mundos']
ok=lambda f:sum(t[1] for t in f['tareas'])
def ic(X,n=10000):
    r=random.Random(11); B=[]
    for _ in range(n):
        s=[X[r.randrange(60)] for _ in range(60)]; m=sum(b for _,b in s); B.append(100*sum(a for a,_ in s)/m if m else 0)
    B.sort(); return '%+.2f [%+.2f a %+.2f]'%(100*sum(a for a,_ in X)/sum(b for _,b in X),B[int(.025*n)],B[int(.975*n)])
G={(v,k):(t,c) for v,k,t,n,c,_ in json.load(open(D+'g3.json'))}; print('mundos clasificados',len(G),collections.Counter(G.values()))
for n,q in (('fuera',lambda g:g[1]=='fuera'),('fuera F4',lambda g:g==('F4','fuera')),('fuera F6',lambda g:g==('F6','fuera')),('mixto o fuera',lambda g:g[1]!='dentro')):
    S={x for x,g in G.items() if q(g)}
    for o in ('ric','mix','rsp','sin_inventa'):
        print(n,len(S),'frente a',o,ic([(sum(ok(L['con'][v][k])-ok(L[o][v][k]) for k in range(10) if (v,k) in S),8*sum((v,k) in S for k in range(10))) for v in range(60)]))
    print('   tareas',{o:round(100*sum(ok(L[o][v][k]) for v,k in S)/8/len(S),1) for o in L},'prediccion',{o:round(100*sum(L[o][v][k]['pred_ajena'][0] for v,k in S)/sum(L[o][v][k]['pred_ajena'][2] for v,k in S),1) for o in L})
R={(x[0],x[1]):(x[2],x[3]) for x in map(json.loads,open(D+'rp_agente_planrival.jsonl'))}; print('replanificados',collections.Counter(t for t,_ in R.values()))
print('C3 con plan del rival en F1 F8 F10:',ic([(sum(R.get((v,k),(0,ok(L['con'][v][k])))[1]-ok(L['ric'][v][k]) for k in range(10)),80) for v in range(60)]))
for t in ('F1','F8','F10'): print(t,{n:round(sum(z)/len(z)/.08,1) for n,z in (('agente',[ok(L['con'][v][k]) for (v,k),x in R.items() if x[0]==t]),('plan del rival',[x[1] for x in R.values() if x[0]==t]),('ric',[ok(L['ric'][v][k]) for (v,k),x in R.items() if x[0]==t]))})

import csv,sys,random
from statistics import median,mean
d={}
for r in csv.DictReader(open(sys.argv[1])):d.setdefault((int(r['metric']),int(r['mode']),int(r['world'])),[]).append(float(r['ns']))
rng=random.Random(5);W=sorted({k[2] for k in d});nm=['programa','global2MiB','tabla4K','tabla256','general32B']
for met,t in enumerate(['11 entradas repetidas, ns/llamada','entradas distintas, ns/llamada','episodio 50 con construccion, ns','episodio 50 con banco, ns']):
    v={m:[median(d[met,m,w]) for w in W] for m in range(5)};print(t,{nm[m]:round(mean(v[m]),2) for m in v})
    for m in range(1,5):
        f=lambda z:100*(1-sum(v[0][i] for i in z)/sum(v[m][i] for i in z));q=sorted(f(rng.choices(range(len(W)),k=len(W))) for _ in range(2000))
        print('   ahorro % del programa frente a',nm[m],'%.1f [%.1f; %.1f]'%(f(range(len(W))),q[50],q[-51]))

"""H80 en semillas nuevas: consultas y trayectorias reservadas certificadas. Uso: prog CARPETA_H75 acciones mundos"""
import sys,random
sys.path.insert(0,sys.argv[1])
from experiment import Domain,World,Agent
A,W=int(sys.argv[2]),int(sys.argv[3]);M=['lazy_symbolic','refine_plus','adaptive','integrated','refine_entropy','passive'];R={m:[] for m in M};C={m:[] for m in M}
for q,n in [(2,5),(3,4)]:
    d=Domain(q,n,A)
    for i in range(W):
        w=World(d,3200000+i);o=lambda a,x:w.f[a][x]
        for m in M:
            g=Agent(d,m,i)
            for s,p in w.train:
                assert g.task(o,s,p)==w.run(s,p);g.explore(o)
            f=g.frozen(w.test);assert all(y is None or y==w.run(s,p) for y,(s,p) in zip(f,w.test))
            R[m].append(len(g.log));C[m].append(sum(y is not None for y in f)/.6)
r=random.Random(3);N=2*W
for m in M:
    D=[a-b for a,b in zip(R[m],R['lazy_symbolic'])];v=sorted(sum(r.choices(D,k=N))/N for _ in range(10000))
    print(A,m,'consultas',round(sum(R[m])/N,3),'cobertura',round(sum(C[m])/N,2),'dif con lazy',round(sum(D)/N,3),[round(v[249],3),round(v[9749],3)],'gana/empata/pierde lazy',sum(x>0 for x in D),sum(x==0 for x in D),sum(x<0 for x in D))

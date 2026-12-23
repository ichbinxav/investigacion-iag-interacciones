"""10c (posterior, exploratorio): 40 tareas. Refinar solo lo pedido hasta el uso u de cada accion y despues identificar del todo."""
import sys,random
W=int(sys.argv[2]);S0=int(sys.argv[3]);sys.path.insert(0,sys.argv[1])
from experiment import Domain,World,Agent
r=random.Random(9);acc={}
for q,nn in ((2,5),(3,4)):
    d=Domain(q,nn,24)
    for i in range(W):
        w=World(d,S0+i);o=lambda a,x:w.f[a][x]
        for T in (2,8,40):
            fila=[]
            for u in (0,1,2,3,5,8,999):
                A=Agent(d,'refine_entropy',i);n=0;uso=[0]*d.A
                for s,p in w.train[:T]:
                    for a in p:
                        uso[a]+=1
                        if uso[a]>u:
                            while A.b[a].bit_count()>1:
                                x=A.best_entropy(A.b[a])[1];A.b[a]&=d.mask(x,o(a,x));n+=1
                        elif d.pred(A.b[a],s) is None:
                            x=A.refine_probe(A.b[a],s);A.b[a]&=d.mask(x,o(a,x));n+=1
                        s=d.pred(A.b[a],s)
                fila.append(n)
            acc.setdefault(T,[]).append(fila)
for T,v in acc.items():
    n=len(v);S='tareas %d'%T
    for k,u in enumerate((0,1,2,3,5,8,'siempre')):
        dd=[x[k]-x[0] for x in v];z=sorted(sum(r.choices(dd,k=n))/n for _ in range(2000));S+=' | u=%s %.2f [%+.2f;%+.2f]'%(u,sum(x[k] for x in v)/n,z[50],z[1949])
    print(S)

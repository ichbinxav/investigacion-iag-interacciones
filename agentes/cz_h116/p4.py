"""Mutantes hondos: tras un estado, un camino de k estados copiados y un cambio al final. <=N estados."""
import sys,json
sys.path.insert(0,sys.argv[2]); sys.path.insert(0,sys.argv[1])
from propio import *; from rival import *; from random import Random
from isolated import bootstrap; from run import benchmark; from worlds import source; from compact import optimize
seed,cada,nm=map(int,sys.argv[3:6]); g,_=bootstrap(); R=Random(77); C=dict(modelos=0,mut=0,vivos_c=0,vivos_d=0,vivos_techo6=0,mut6=0); mata=[]
def mutante(p,N):
    m=len(p); k=N-m; q=[list(r) for r in p]; n=len(p[0]); act=R.randrange(m); prof=R.randint(max(0,k-1),k)
    for j in range(prof):
        op=[(a,i) for a in range(n) for i,c in enumerate(q[act][a]) if c!='x']
        if not op: break
        a,i=R.choice(op); d=ord(q[act][a][i])-65
        q.append(list(q[d])); r=q[act][a]; q[act][a]=r[:i]+chr(64+len(q))+r[i+1:]; act=len(q)-1
    a=R.randrange(n); r=q[act][a]; pos=[i for i,c in enumerate(r) if c!='x']; t=R.random()
    if pos and t<.6 and m>1:
        i=R.choice(pos); q[act][a]=r[:i]+chr(65+R.randrange(len(q)))+r[i+1:]
    elif pos and t<.8:
        i=R.choice(pos); q[act][a]=(r[:i]+r[i+1:]) 
    else: q[act][a]=R.choice([r+'x','x'+r])
    return q
for fam,L in benchmark(seed).items():
    for i,p in enumerate(L):
        if i%cada: continue
        c,hc=optimize(g,*source(p),walk=True); d,hd,rep,tr=rival(g,*source(p),semilla=i)
        m=len(c['model']); C['modelos']+=1
        c6=optimize(g,*source(p),bound=max(m,6),walk=False)[1] if m<=6 else None
        for _ in range(nm):
            q=mutante(c['model'],7)
            if equivalentes(q,c['model']) is True: continue
            C['mut']+=1; mq=M(q)
            k=sum(mq.out(0,w)!=y for w,y in hc.items()); mata.append(k); C['vivos_c']+=k==0
            # el rival trabaja con su propia numeracion pero la misma funcion
            C['vivos_d']+=not any(mq.out(0,w)!=y for w,y in hd.items())
            if c6: C['mut6']+=1; C['vivos_techo6']+=not any(mq.out(0,w)!=y for w,y in c6.items())
mata.sort(); C['muertos_por_1_palabra']=sum(k==1 for k in mata); C['por_2']=sum(k==2 for k in mata); C['mediana']=mata[len(mata)//2]
print(C); json.dump(C,open(sys.argv[1]+'/p4.json','w'))

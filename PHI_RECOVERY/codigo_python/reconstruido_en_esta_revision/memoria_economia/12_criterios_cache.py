"""PHI-79/81: elegir entre 16 criterios de expulsion con 4.000 tareas y aplicarlo a 16.000. Coste simulado = suma de costes de los fallos.
Documento: elegido 322.093, LRU 369.695 (-12,9 %), aprender 1.528.267 (32 bloques para amortizar). Traza y criterios MIOS."""
import random, time
from statistics import mean
from collections import OrderedDict
C=60
def traza(sem,n,deriva=False):
    r=random.Random(sem); q=random.Random(77); U=1500; cos=[q.choice((5,10,20,60,150)) for _ in range(U*3)]; w=[1/(i+1)**.8 for i in range(U)]; per=list(range(U)); q.shuffle(per); T=[]
    ks=r.choices(range(U),w,k=n)
    for i,k in enumerate(ks):
        z=per[k]
        if deriva: z=(z+(i//2000)*400)%U
        T.append((z,cos[z]))
    return T
def corre(T,crit,ejec=None):
    """crit=(alfa,beta,gamma): valor = frec^alfa * coste^beta / edad^gamma; expulsa el menor. Devuelve coste de los fallos."""
    a,b,g=crit; M={}; tot=0
    for i,(k,c) in enumerate(T):
        e=M.get(k)
        if e: e[0]+=1; e[1]=i; continue
        tot+=c
        if len(M)>=C:
            q=min(M,key=lambda z:(M[z][0]**a*M[z][2]**b)/(i-M[z][1])**g); del M[q]
        M[k]=[1,i,c]
    return tot
def lru(T):
    M=OrderedDict(); tot=0
    for k,c in T:
        if k in M: M.move_to_end(k); continue
        tot+=c
        if len(M)>=C: M.popitem(last=False)
        M[k]=1
    return tot
def gdsf(T,rec=False):
    """GreedyDual con frecuencia y coste: prioridad = L + frec*coste. SIN aprendizaje. rec=True recuerda la frecuencia de lo expulsado"""
    M={}; F={}; Lz=0; tot=0
    for k,c in T:
        if k in M: F[k]+=1; M[k]=Lz+F[k]*c; continue
        tot+=c; F[k]=F.get(k,0)+1 if rec else 1
        p=Lz+F[k]*c
        if len(M)>=C:
            q=min(M,key=M.get)
            if rec and M[q]>=p: continue          # no admitir si vale menos que lo peor guardado
            Lz=M[q]; del M[q]
        M[k]=p
    return tot
CR=[(a,b,g) for a in (0,1) for b in (0,1) for g in (0,.5,1,2)]
assert len(CR)==16
for der in (False,True):
    R=[]
    for sem in range(4):
        E,T=traza(10+sem,4000,der),traza(50+sem,16000,der)
        t=time.perf_counter(); ent=[corre(E,c) for c in CR]; dt=1e3*(time.perf_counter()-t); j=min(range(16),key=ent.__getitem__)
        R.append((lru(T),corre(T,CR[j]),gdsf(T),gdsf(T,True),sum(ent),dt,CR[j],lru(E)))
    L,P,G,GR,A,dt,_,Le=[mean(r[i] for r in R) if i!=6 else 0 for i in range(8)]
    print(f"{'con deriva' if der else 'estable'}: LRU {L:,.0f} | elegido {P:,.0f} ({100*(P/L-1):+.1f} %) | GreedyDual frec*coste {G:,.0f} ({100*(G/L-1):+.1f} %) | idem recordando frecuencias {GR:,.0f} ({100*(GR/L-1):+.1f} %)")
    print(f"   criterios elegidos (alfa frec, beta coste, gamma edad): {[r[6] for r in R]}")
    if P<L: print(f"   aprender ejecutando de nuevo cada criterio: {A:,.0f} de coste -> amortiza tras {A/(L-P):.1f} bloques de 16.000")
    print(f"   aprender REPITIENDO EL REGISTRO (cada tarea se calcula una vez, luego se simula): coste extra 0 si esas 4.000 tareas habia que hacerlas; con LRU mientras tanto cuestan {Le:,.0f}; simular los 16 criterios: {dt:.0f} ms")

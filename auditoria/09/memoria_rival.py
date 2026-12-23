"""Auditoria 09. Dos comprobaciones con programa propio.
1) El plan fijo con parada de 761 leyes, simulado ley a ley (sin la formula agregada de gauss_y_orden_fijo.py).
2) Q22: el informe dice que la memoria deja de compensar por debajo del 20-25 % de repeticion. Es de ESE programa o de la memoria?
   Rival: cada pregunta de comprobacion es a la vez una ecuacion para reaprender (si falla, faltan 64-m, no 64), y las leyes frecuentes pesan mas.
   Simulacion sin ruido, semillas nuevas 9100+. Todo cuenta: 1 lectura del termino independiente + preguntas."""
import itertools, math, random, statistics as st
par=lambda v:v.bit_count()&1
# 1
P=list(itertools.product(range(5),repeat=3)); M=[e for e in itertools.product(range(3),repeat=3) if sum(e)<=2]
val=lambda e,p:(p[0]**e[0]*p[1]**e[1]*p[2]**e[2])%5
L=[()]+[((m,c),) for m in M for c in range(1,5)]+[((m,c),(k,d)) for m,k in itertools.combinations(M,2) for c in range(1,5) for d in range(1,5)]; assert len(L)==761
f=lambda l,p:sum(c*val(m,p) for m,c in l)%5
for nom,Q in (('del informe',((2,1,1),(2,0,2),(1,3,2),(0,3,4),(1,2,1))),('el encontrado',((3,4,3),(1,1,0),(1,0,4),(4,1,1),(1,4,2)))):
    def corre(Q):
        T=[tuple(f(l,p) for p in Q) for l in L]; assert len(set(T))==761; tot=0; rep={}
        for t in T:
            k=1
            while sum(u[:k]==t[:k] for u in T)>1: k+=1
            tot+=k; rep[k]=rep.get(k,0)+1
        return tot/761,rep
    m,r=corre(Q); print(f'1) plan fijo {nom}, parando al quedar una: media {m:.4f}, reparto {r} -> arbol adaptativo (4.3574) ahorra {100*(1-4.3574/m):.1f} %')
# 2
def tareas(s,rep,N=2000):
    r=random.Random(s); lib=[r.getrandbits(64) for _ in range(32)]; return [r.choice(lib) if r.random()<rep else r.getrandbits(64) for _ in range(N)]
def original(T,dl,s):
    r=random.Random(s); mem=[]; ya=set(); c=e=0; V=math.ceil(math.log2(1/dl))
    for a in T:
        c+=1; cand=mem
        while len(cand)>1: x=r.getrandbits(64); y=par(a&x); c+=1; cand=[z for z in cand if par(z&x)==y]
        p=cand[0] if cand else None
        if p is not None:
            for _ in range(V):
                x=r.getrandbits(64); c+=1
                if par((a^p)&x): p=None; break
        if p is None:
            p=a; c+=64
            if p not in ya: ya.add(p); mem.append(p)
        e+=p!=a
    return c,e
def rival(T,dl,s):
    r=random.Random(s); mem={}; tot=0; c=e=0
    for a in T:
        c+=1; F={}; m=0; p=None; viv=[(math.ceil(math.log2(tot/k/dl)),z) for z,k in mem.items()]
        while viv:
            if len(viv)==1 and viv[0][0]<=m: p=viv[0][1]; break
            if min(viv)[0]>=64: break
            x=z=r.getrandbits(64)
            while z:
                k=z.bit_length()-1
                if k not in F: break
                z^=F[k]
            if not z: continue
            F[z.bit_length()-1]=z; y=par(a&x); c+=1; m+=1; viv=[t for t in viv if par(t[1]&x)==y]
        if p is None: c+=64-m; p=a
        mem[p]=mem.get(p,0)+1; tot+=1; e+=p!=a
    return c,e
print('2) preguntas / preguntas sin memoria (65 por tarea), delta 1e-3, 2.000 tareas, 3 semillas nuevas')
for rep in (0,.1,.2,.3,.5,.9):
    A=[];B=[];ea=eb=0
    for s in range(9100,9103):
        T=tareas(s,rep); a,x=original(T,1e-3,s); b,y=rival(T,1e-3,s); A.append(a/130000);B.append(b/130000);ea+=x;eb+=y
    print(f'   repeticion {rep:.0%}: programa Q22 {st.mean(A):.3f} [{min(A):.3f}-{max(A):.3f}]  rival {st.mean(B):.3f} [{min(B):.3f}-{max(B):.3f}]  leyes falsas aceptadas {ea} y {eb} de 6000',flush=True)

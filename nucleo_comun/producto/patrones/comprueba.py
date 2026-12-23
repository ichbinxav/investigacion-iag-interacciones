# Casos pequeños de los teoremas y rival con avisos (este rival se añadió DESPUÉS de ver los resultados).
import json, random, itertools
from fractions import Fraction as F
r=json.load(open("resultados.json")); med=lambda v:sum(v)/len(v)
riv=[(q["rival_mb"][0]*q["rival_mb"][1]+7*(18+3*q["rival_mb"][0]/64*q["rival_mb"][1]))/2048 for q in r]
print("rival+avisos",[round(v,4) for v in riv],round(med(riv),4),"RPL",round(med([q["RPL"] for q in r]),4),"gana RPL",sum(q["RPL"]<v for q,v in zip(r,riv)))
print("gana PL",sum(q["PL"]<q["rival"] for q in r),"pixeles: PL",round(med([q["pix_PL"] for q in r]),1),"L",round(64*med([q["L"] for q in r]),1),"rival",med([q["rival_mb"][0] for q in r]),"PL/suelo",round(med([q["PL"] for q in r])/med([q["suelo"] for q in r]),2))
# T3: bits medios para comparar un entero de B bits con T
for B in (1,2,3,4,8,10):
    peor=0
    for T in range(2**B+1):       # pregunta x>=T
        s=0
        for x in range(2**B):
            n=0
            while n<B and (x>>(B-n)<<(B-n))<T<=(x>>(B-n)<<(B-n))+2**(B-n)-1: n+=1
            s+=n
        peor=max(peor,F(s,2**B))
    assert peor<2; print("T3",B,float(peor))
# T4: mensajes minimos constantes a trozos con error <= e: voraz = fuerza bruta
random.seed(1); mal=0
for _ in range(300):
    n=random.randint(1,9); x=[random.randint(0,8) for _ in range(n)]; e=random.randint(0,3)
    g=0; lo=1; hi=0
    for v in x:
        lo2,hi2=max(lo,v-e),min(hi,v+e)
        if g==0 or lo2>hi2: g+=1; lo,hi=v-e,v+e
        else: lo,hi=lo2,hi2
    b=min(1+sum(c) for c in itertools.product((0,1),repeat=n-1) if all(max(s)-min(s)<=2*e for s in (lambda cs:[x[i:j] for i,j in zip([0]+cs,cs+[n])])([i+1 for i,k in enumerate(c) if k])))
    mal+=g!=b
print("T4 fallos",mal,"de 300")
# T1: x1 o (x2 y x3) en 111: certificados irreducibles
f=lambda z:z[0] or (z[1] and z[2]); ok=lambda S:all(f([1 if i in S else k for i,k in enumerate(c)]) for c in itertools.product((0,1),repeat=3))
print("T1",[S for m in range(4) for S in itertools.combinations(range(3),m) if ok(S) and not any(ok(tuple(set(S)-{i})) for i in S)])

# Teorema 1 por fuerza bruta: minimo de bloques = voraz por anchura, casos pequeños
import itertools, random
r=random.Random(0); n=0
for _ in range(3000):
    w=[r.randint(0,9) for _ in range(r.randint(1,7))]; tau=r.randint(0,12)/2
    bruta=min(len(S) for z in range(len(w)+1) for S in itertools.combinations(range(len(w)),z) if sum(w)-sum(w[i] for i in S)<=2*tau)
    s=sorted(w,reverse=True); g=next(z for z in range(len(w)+1) if sum(s[z:])<=2*tau); assert g==bruta; n+=1
print('casos correctos:',n)

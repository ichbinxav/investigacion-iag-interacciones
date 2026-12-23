# Refutador de 36: teoremas 1 y 2 con tres respuestas, y la conjetura de "un bit, c preguntas"
import itertools as I, random, math, functools
R=random.Random(5); mal=0
for _ in range(1500):
    m=R.choice([3,4,5]); q=R.choice([2,3]); H=list({tuple(R.randrange(q) for _ in range(m)) for _ in range(R.randrange(2,14))}); n=len(H)
    vis={frozenset(H)}; F=list(vis)
    while F:
        V=F.pop()
        for x in range(m):
            for y in range(q):
                W=frozenset(h for h in V if h[x]==y)
                if W and W not in vis: vis.add(W); F.append(W)
    s=0
    for f in H: s=max(s,len({[i for i in range(m) if f[i]!=g[i]][0] for g in H if 1==sum(a!=b for a,b in zip(f,g))}))
    # estrella sobre subconjuntos de preguntas
    for k in range(m,s,-1):
        if any(all(any(all((g[i]!=f[i])==(i==x) for i in S) for g in H) for x in S) for S in I.combinations(range(m),k) for f in H): s=k; break
    # separables: dos dudas se distinguen por lo que fuerzan
    firma={tuple((lambda A:A.pop() if len(A)==1 else None)({h[x] for h in V}) for x in range(m)) for V in vis}
    mal+= not(s<=math.log2(len(vis))+1e-9<=math.log2(sum(math.comb(m,i)*q**i for i in range(s+1)))+2e-9) or len(firma)!=len(vis)
print('T1 con 2 y 3 respuestas, 1500 listas: fallos',mal)
# T4 optimo exacto por fuerza bruta m=4, y 1 y 2 bits; recordatorio de la cota
def opt(m,k):
    Z=range(1<<m); best=0       # se eligen k-1 conjuntos T; cada Z va al mayor T contenido
    for T in I.combinations_with_replacement(Z,k-1): best=max(best,sum(max([bin(t).count('1') for t in T if t&z==t]+[0]) for z in Z)/2**m)
    return best
print('T4 m=5: 1 bit',opt(5,2),'2 bits',opt(5,4))
# rival: guardar la historia. bits de historia frente al tramo en el experimento propuesto
for D in (4,7,10): print('historia de',D,'datos entre 25 preguntas y 5 respuestas:',round(D*math.log2(125),1),'bits; tramo de 4625 leyes: 13.2 bits')

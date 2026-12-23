"""34: comprueba por fuerza bruta los teoremas 1 (alcance), 1b (con lenguajes de prefijo) y 3 (paleta) en casos minimos."""
import itertools as I
F=list(I.product((0,1),repeat=2)); n=len(F)          # las 4 funciones de 2 puntos a {0,1}
SS=[s for k in range(3) for s in I.combinations(range(2),k)]
def kraft(K): return sum(2.**-k for k in K)<=1
def ensena(K,S,f): return all(K[g]>K[f] for g in range(n) if g!=f and all(F[g][x]==F[f][x] for x in S))
def alcance(K,S,f): return min([K[g]-K[f] for g in range(n) if g!=f and all(F[g][x]==F[f][x] for x in S)],default=99)
def t1(top,c,prefijo):
    mal=tot=fuera=0; TB=[K for K in I.product(range(top+c+1),repeat=n) if not prefijo or kraft(K)]
    for K in I.product(range(top+1),repeat=n):
        if prefijo and not kraft(K): continue
        V=[B for B in TB if max(abs(a-b) for a,b in zip(K,B))<=c]
        for S in SS:
            for f in range(n):
                todos=all(ensena(B,S,f) for B in V); al=alcance(K,S,f)>2*c
                if al and not todos: mal+=1                       # suficiencia: nunca
                if todos and not al:                              # necesidad
                    riv=[g for g in range(n) if g!=f and all(F[g][x]==F[f][x] for x in S) and K[g]-K[f]<=2*c]
                    if not prefijo or any(K[g]>=c+1 for g in riv): mal+=1
                    else: fuera+=1
                tot+=1
    return tot,mal,fuera
print('T1 sin prefijo, c=1:',t1(3,1,False)); print('T1b con Kraft, c=1:',t1(4,1,True))
# T3: numero cromatico del grafo |K(f)-K(g)|<=m contra la ventana mas llena
def colorea(K,m,q):
    def r(i,c):
        if i==len(K): return True
        return any(all(not(abs(K[i]-K[j])<=m and c[j]==k) for j in range(i)) and r(i+1,c+[k]) for k in range(min(q,max(c,default=-1)+2)))
    return r(0,[])
mal=tot=0
for K in I.combinations_with_replacement(range(7),6):
    for m in range(5):
        W=max(sum(l<=k<=l+m for k in K) for l in range(7)); tot+=1
        mal+= (not colorea(K,m,W)) or (W>1 and colorea(K,m,W-1))
        mal+= any(abs(K[i]-K[j])<=m and i%W==j%W for i in range(6) for j in range(i))
print('T3 (casos, fallos):',tot,mal)

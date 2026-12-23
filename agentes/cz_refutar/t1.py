"""1: dos estimulos separan las 2632 reglas (evaluador propio) y minimax 3f+2."""
from itertools import combinations
from functools import lru_cache
x=[2,7,23,39,52,61,66,68,75,82,83,96,111,113,120,125];y=[124,120,117,113,110,107,104,88,68,61,43,39,35,29,25,10]
c=lambda v:0 if v<0 else 127 if v>127 else v
firmas={};n=0
R=[('c',i,i) for i in range(16)]+[(o,i,j) for o in 'mMg' for i,j in combinations(range(16),2)]
f={'c':lambda a,b:a,'m':min,'M':max,'g':lambda a,b:abs(a-b)}
for o,i,j in R:
    for d in range(-3,4):n+=1;firmas.setdefault((c(f[o](x[i],x[j])+d),c(f[o](y[i],y[j])+d)),[]).append((o,i,j,d))
print('reglas',n,'firmas distintas',len(firmas),'choques',[v for v in firmas.values() if len(v)>1])
# minimax adaptativo: hipotesis copia i, min, max. Pregunta A (xi<xj): copia=min; B: copia=max; E (empate): iguales las tres.
# estado = mentiras que habria necesitado cada hipotesis; muere si pasa de f. La respuesta puede ser cualquiera de los dos valores u otro.
Q=[(0,0,1),(0,1,0),(0,0,0)] # valor que predice (copia,min,max)
def coste(f):
    @lru_cache(None)
    def V(s):
        viv=[k for k in range(3) if s[k]<=f]
        if len(viv)<=1:return 0
        best=99
        for q in Q:
            peor=0
            for r in (0,1,2):  # 2 = valor ajeno: miente para todas
                t=tuple(min(f+1,s[k]+(q[k]!=r)) for k in range(3))
                if all(v>f for v in t):continue
                if t==s:peor=99;break
                peor=max(peor,1+V(t))
            best=min(best,peor)
        return best
    return V((0,0,0))
for f_ in range(6):print('f',f_,'minimax',coste(f_),'3f+2 =',3*f_+2)

"""¿Vale ClipAudit con CUALQUIER número de respuestas? N=40. Suma de riesgos por parejas, maximizada con mochila sobre todas las composiciones."""
import math, json
from fractions import Fraction as F
N=40; be=json.load(open('rival.json'))['beta']
def g(A,B):                                  # caminos exactos (enteros): la falsa toca a-b >= beta*raiz(a+b)
    W=[[0]*(B+1) for _ in range(A+1)]; W[0][0]=1; mal=0
    for a in range(A+1):
        for b in range(B+1):
            if a+b==0: continue
            w=(W[a-1][b] if a else 0)+(W[a][b-1] if b else 0)
            if a-b>=be*math.sqrt(a+b): mal+=w*math.comb(A+B-a-b,A-a)
            else: W[a][b]=w
    return F(mal,math.comb(A+B,A))
peor=(F(0),0)
for B in range(1,N):
    v=[F(0)]*(N-B+1)
    for s in range(1,N-B+1): v[s]=max([v[s-1]]+[v[s-A]+g_ for A,g_ in G if A<=s]) if (G:=[(A,g(A,B)) for A in range(1,min(B,s)+1)]) else v[s-1]
    peor=max(peor,(v[-1],B))
r={'cota de riesgo, cualquier numero de respuestas':float(peor[0]),'B':peor[1],'g(20,20)':float(g(20,20)),'g(13,13)':float(g(13,13)),'unanimes para parar':next(n for n in range(1,41) if n>=be*math.sqrt(n))}
print(r); json.dump(r,open('varias.json','w'))

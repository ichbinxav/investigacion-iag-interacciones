# Umbral de estabilizacion: a_d(x,H)=(L_d(x,H)-dC(x)) debe ser constante en d para todo historial alcanzable. Compara con D1=max(n,kappa) y M.
import json
def caso(n,B):
    Q=[(a,b) for a in range(n) for b in range(a+1,min(n,a+B)+1)];K=[sum(1<<i for i in range(a,b)) for a,b in Q];M=len(Q)
    kap=sum(min(l,n-l+1) for l in range(1,B+1));D1=max(n,kap);U=0;alc=0;peor=None;sube=0
    for x in range(1<<n):
        ones=[i for i in range(n) if x>>i&1];Z=[];i=0
        while i<n:
            if x>>i&1:i+=1;continue
            j=i
            while j<n and not x>>j&1:j+=1
            Z.append((i,j));i=j
        def exc(H,d):
            c=[0]*n
            for q in range(M):
                if H>>q&1:
                    h=K[q]&x
                    if h and not h&(h-1):c[h.bit_length()-1]+=1
                    elif not h:
                        for p in range(*Q[q]):c[p]+=1
            t=bin(H).count('1')+sum(max(0,d-c[p]) for p in ones)-d*len(ones)
            for a,b in Z:
                E={}
                for p in range(a,b):E[p]=max(E.get(p-1,0),E.get(p-B,0)+max(0,d-c[p]))
                t+=E[b-1]-d*(-(-(b-a)//B))
            return t
        # historiales alcanzables: cada consulta separa a los candidatos que siguen
        vis={0};pila=[(0,tuple(range(1<<n)))]
        while pila:
            H,S=pila.pop();v=[exc(H,d) for d in range(1,max(M,D1)+2)]
            sube+=any(v[i+1]>v[i] for i in range(len(v)-1))
            u=next(i for i in range(len(v)) if all(w==v[-1] for w in v[i:]))+1
            if u>U:U=u;peor=(x,[Q[q] for q in range(M) if H>>q&1])
            alc+=1
            for q in range(M):
                if not H>>q&1 and H|1<<q not in vis:
                    r=bool(x&K[q]);S2=tuple(y for y in S if bool(y&K[q])==r)
                    if len(S2)<len(S):vis.add(H|1<<q);pila.append((H|1<<q,S2))
    return dict(n=n,B=B,M=M,kappa=kap,D1=D1,umbral_exacto_punto_a_punto=U,historiales=alc,subidas=sube,peor=peor)
with open('xliii_umbral.jsonl','w') as f:
    for n,B in [(1,1),(2,1),(2,2),(3,1),(3,2),(3,3),(4,1),(4,2),(4,3),(4,4),(5,1),(5,2),(5,3)]:
        r=caso(n,B);print(r,flush=True);f.write(json.dumps(r)+'\n');f.flush()
from fractions import Fraction as F
g=18;num=18*(F(53,45)-1)/F(13,35)+(F(10,9)-1)/F(2,3);den=18/F(13,35)+1/F(2,3)+g
print('cota 128, f=2:',1+num/den,float(num/den),'XLIV: 5986/5301 =',F(5986,5301)==1+num/den)

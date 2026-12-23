# 1) unos seguidos: profundidad exacta, suma con signo y regla n mod (w+1).  2) enumeradores de pesos posibles para 26 filas Walsh.
import sys
from functools import lru_cache
from math import comb
out=open('comprueba.txt','w')
def P(*a):
    print(*a); print(*a,file=out,flush=True)
mal=tot=0
for w in range(1,6):
    fila=[]
    for n in range(w,10):
        @lru_cache(None)
        def D(s):
            # s: 0,1,2=sin leer
            if any(all(c==1 for c in s[i:i+w]) for i in range(n-w+1)): return 0
            if all(0 in s[i:i+w] for i in range(n-w+1)): return 0
            return 1+min(max(D(s[:i]+(0,)+s[i+1:]),D(s[:i]+(1,)+s[i+1:])) for i in range(n) if s[i]==2)
        d=D((2,)*n)
        sg=sum((-1)**bin(x).count('1') for x in range(1<<n) if '1'*w not in format(x,'0%db'%n))
        ev=n%(w+1) in (0,w)
        tot+=1; mal+= (d==n)!=ev or (sg!=0)!=ev
        fila.append((n,d,sg))
    P('w',w,'(n,profundidad,suma con signo)',fila)
P('casos',tot,'discrepancias con n mod (w+1) en {0,w}:',mal)
def K(n,j,i): return sum((-1)**s*comb(i,s)*comb(n-i,j-s) for s in range(j+1))
def dual(n,A,k):
    r=[]
    for j in range(n+1):
        t=sum(a*K(n,j,i) for i,a in A.items())
        if t%(1<<k) or t<0: return None
        r.append(t>>k)
    return r
for n in (24,25,26,27):
    # C' = [n,9] con el vector todo unos, pesos 9..n-9 (y 0,n); se separa la mitad par si la hay
    sols=0; ej=None
    pes=list(range(9,n-8))
    import itertools
    if n%2==0:
        # todo par, o mitad par (dim 8, contiene 1) + mitad impar
        ev=[p for p in pes if p%2==0]; od=[p for p in pes if p%2]
        def rep(ps,total):
            med=n//2; prs=[p for p in ps if p<med]; c=med in ps
            def rec(i,rest):
                if i==len(prs):
                    if c: yield {med:rest}
                    elif rest==0: yield {}
                    return
                for a in range(rest//2+1):
                    for r in rec(i+1,rest-2*a):
                        r=dict(r); r[prs[i]]=a; r[n-prs[i]]=a; yield r
            yield from rec(0,total)
        todo=[x for x in rep(ev,510) if dual(n,{**x,0:1,n:1},9)] if ev else []
        E=[x for x in rep(ev,254) if dual(n,{**x,0:1,n:1},8)]
        for x in E:
            for y in rep(od,256):
                if dual(n,{**x,**y,0:1,n:1},9): sols+=1; ej=(x,y)
        P('n',n,'todo par',len(todo),'mitades pares',E,'combinaciones',sols,'ejemplo',ej)
    else:
        # n impar: complementar cambia paridad; mitad par dim 8, pesos pares e<=n-9, y su complemento
        ev=[p for p in pes if p%2==0]
        def rec(i,rest):
            if i==len(ev)-1: yield {ev[i]:rest}; return
            for a in range(rest+1):
                for r in rec(i+1,rest-a): r[ev[i]]=a; yield r
        if len(ev)<=4:
            for x in rec(0,255):
                # filtro rapido: momento segundo
                s=n*n+sum(a*(n-2*i)**2 for i,a in x.items())
                if (s-256*n)%512 or s<256*n: continue
                if dual(n,{**x,0:1},8) is None: continue
                y={n-i:a for i,a in x.items()}
                z={0:1,n:1}
                for q in (x,y):
                    for i,a in q.items(): z[i]=z.get(i,0)+a
                if dual(n,z,9): sols+=1; ej=x
            P('n',n,'enumeradores posibles',sols,'ejemplo',ej)
        else: P('n',n,'no enumerado: demasiados pesos',ev)

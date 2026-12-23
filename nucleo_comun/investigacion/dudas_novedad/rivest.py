# Lecturas de la regla de la derecha (k=w) y del algoritmo de Rivest 1977, mismas posiciones y mismo orden, hasta la primera ventana de unos.
def regla(x,w):
    n=len(x); L=[]; v={}
    for s in range(n-w+1):
        while True:
            c=[v.get(i) for i in range(s,s+w)]
            if 0 in c: break
            if None not in c: return L
            i=max(i for i in range(s,s+w) if i not in v); v[i]=x[i]; L.append(i)
    return L
def rivest(x,w):
    n=len(x); r=i=j=0; L=[]
    while r+w<=n:
        p=r+w-j-1; L.append(p)
        if x[p]==1: j+=1
        else: r=r+w-j; i=j; j=0
        if i+j==w: return L
    return L
f=open('rivest.txt','w'); mal=cad=mf=0
for w in range(2,7):
    for n in range(w,15):
        M=0
        for b in range(1<<n):
            x=[b>>i&1 for i in range(n)]; a=regla(x,w); c=rivest(x,w); cad+=1; mal+= a!=c; M=max(M,len(a))
        t=n%(w+1); mf+= M!=(n if t in(0,w) else n-t)
    s=f'w={w}: cadenas {cad}, secuencias distintas {mal}, maximos distintos de la formula de Rivest {mf}'; print(s); print(s,file=f,flush=True)

"""9: prueba finita de que las 27 preguntas valen para las 2^64 filas. Construccion escrita desde el enunciado de Lindstrom."""
q=27;N=64
def sub(a):return [x for x in range(a+1) if x&~a==0]
filas=[[0]*N for _ in range(q+1)];dueno=[];S={};k=0
for a in range(1,q+1):
    p=bin(a).count('1');par=[x for x in sub(a) if x and bin(x).count('1')%2==0];imp=[x for x in sub(a) if bin(x).count('1')%2]
    for j in range(p):
        s=set(imp) if j==p-1 else set(par[:1<<j]);dueno.append(a)
        for x in range(1,q+1):
            if x&a in s:filas[x][k]=1
        k+=1
assert k==N;ok=True
sg=lambda x:-1 if bin(x).count('1')%2 else 1
for a in range(1,q+1):
    comb=[sum(sg(x)*filas[x][c] for x in sub(a) if x) for c in range(N)]
    for c in range(N):
        b=dueno[c]
        if comb[c] and b!=a and not (a&~b==0 and bin(b).count('1')>bin(a).count('1')):ok=False;print('fallo',a,b)
    w=[comb[c] for c in range(N) if dueno[c]==a];sumas=set()
    for m in range(1<<len(w)):sumas.add(sum(v for i,v in enumerate(w) if m>>i&1))
    if len(sumas)!=1<<len(w):ok=False;print('sumas repetidas',a,w)
print('preguntas',q,'monedas',N,'suma de unos 1..26 =',sum(bin(a).count('1') for a in range(1,27)),'| descifrable para las 2^64 filas:',ok)
# posterior: un solo conteo equivocado en +-1. Se descifra y se vuelve a comprobar con las 27 preguntas.
import random
r=random.Random(8800009);det=0;T=4000
def descifra(y):
    v=[0]*N
    for a in sorted(range(1,q+1),key=lambda a:-bin(a).count('1')):
        cs=[c for c in range(N) if dueno[c]==a]
        if not cs:continue
        t=sum(sg(x)*(y[x]-sum(filas[x][c]*v[c] for c in range(N) if filas[x][c])) for x in sub(a) if x);w=[sum(sg(x)*filas[x][c] for x in sub(a) if x) for c in cs]
        m=next((m for m in range(1<<len(w)) if sum(z for i,z in enumerate(w) if m>>i&1)==t),None)
        if m is None:return None
        for i,c in enumerate(cs):v[c]=m>>i&1
    return v
sil=ab=0
for _ in range(T):
    v=[r.randrange(2) for _ in range(N)];y=[sum(filas[x][c]*v[c] for c in range(N)) for x in range(q+1)];assert descifra(y)==v
    y[r.randrange(1,q+1)]+=r.choice((-1,1));z=descifra(y)
    if z is None:ab+=1
    else:sil+=z!=v
print('un conteo con error +-1 en',T,'filas al azar: avisa al descifrar %.1f %%, da una fila falsa sin aviso %.1f %%'%(100*ab/T,100*sil/T))

# Refutador de 39: fuerza bruta propia (sin monoide) para T2, con mas letras, y T1 con centro de 3 valores
import itertools as I, random, time
R=random.Random(11); t0=time.time()
def tabla(tipo,g,m,A,N,base):
    f={():base[0]}
    for n in range(1,N+1):
        for x in I.product(range(A),repeat=n):
            f[x]= g[x[0]][f[x[1:]]] if tipo=='cola' else (base[1+x[0]] if n==1 else g[x[0]*A+x[-1]][f[x[1:-1]]])
    return f
def choque(f,hip):
    T={}
    for x,y in f.items():
        n=len(x)
        if n<(2 if hip=='centro' else 1): continue
        k={'cola':(x[:1],f[x[1:]]),'cabo':(x[-1:],f[x[:-1]]),'centro':(x[:1]+x[-1:],f[x[1:-1]]) if n>1 else 0}[hip]
        if T.setdefault(k,y)!=y: return n
    return 0
for m,A,N,n in ((2,2,9,0),(3,2,9,250),(4,2,10,150),(3,3,7,100),(5,2,10,60)):
    F=list(I.product(range(m),repeat=m)); W=list(I.product(F,repeat=A)) if not n else [tuple(R.choice(F) for _ in range(A)) for _ in range(n)]
    c={'cabo':{},'centro':{}}
    for g in W:
        f=tabla('cola',g,m,A,N,[0])
        for h in c: k=choque(f,h); c[h][k]=c[h].get(k,0)+1
    print('verdad cola m',m,'letras',A,'hasta',N,'mundos',len(W),c,'cotas',m,m+2,round(time.time()-t0,1),flush=True)
c={}
for _ in range(120):
    f=tabla('centro',[tuple(R.randrange(3) for _ in range(3)) for _ in range(4)],3,2,10,[0]+[R.randrange(3) for _ in range(2)])
    for h in ('cola','cabo'): k=choque(f,h); c[h,k]=c.get((h,k),0)+1
print('verdad centro m=3, cota 23:',c)

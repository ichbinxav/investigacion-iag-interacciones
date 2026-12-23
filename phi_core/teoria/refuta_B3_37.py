# Refutador de 37: ejecuta certifica() TAL COMO ESTA ESCRITA en 37.md, y T2 con 3 valores y codigo propio
import random, itertools as I, os, importlib.util, time
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'37_demuestra.py'); s=importlib.util.spec_from_file_location('d',p); d=importlib.util.module_from_spec(s); s.loader.exec_module(d)
Sabe,recorre,paso=d.Sabe,d.recorre,d.paso
def certifica(E, n, A, r, s0):
    k = Sabe(n, r, A)
    for e in E:
        x = e[0][1]
        for u, o in e[1:]: k.mete(x, u, o); x = o
    h = k.ley()
    if h is None: return 'r refutado', r
    C, Q = recorre(lambda x: [(a, paso(h, x, a)) for a in range(A)], s0)
    for x in Q:
        for a in range(A):
            if any(len(k.posibles(x, a, v)) > 1 for v in range(n)):
                return 'falta probar', x, a
    return 'demostrado con fuerza >=', r, h
t0=time.time()
for rv,rs,n,A,N in ((1,1,6,3,60),(2,2,5,2,40),(2,1,6,2,60)):
    g=random.Random(99+rv+10*rs); c={}; falsas=0
    for _ in range(N):
        w=d.mundo(n,rv,A,g); s0=(0,)*n; E=[]; 
        for ep in range(12):
            x=s0; e=[(None,s0)]
            for _ in range(10): a=g.randrange(A); x=paso(w,x,a); e.append((a,x))
            E.append(e)
        z=certifica(E,n,A,rs,s0); c[z[0]]=c.get(z[0],0)+1
        if len(z)==3 and z[0][0]=='d':
            Q=recorre(lambda x:[(a,paso(w,x,a)) for a in range(A)],s0)[1]; falsas+=any(paso(w,x,a)!=paso(z[2],x,a) for x in Q for a in range(A))
    print('r real',rv,'supuesto',rs,c,'demostrados falsos',falsas,round(time.time()-t0,1),'s',flush=True)
# T2, q=3, una cosa de salida, n=4, r=1 y r=2 (2 valores): forzada si todos los 2r-patrones vistos
g=random.Random(3); mal=c2=0
for q,n,r in ((3,4,1),(2,4,2)):
    X=list(I.product(range(q),repeat=n)); L=[]
    for S in I.combinations(range(n),r):
        for t in I.product(range(q),repeat=q**r): L.append({x:t[sum(x[i]*q**j for j,i in enumerate(S))] for x in X})
    for _ in range(150):
        D=g.sample(X,g.randrange(3,len(X)-1)); f=g.choice(L); V=[l for l in L if all(l[x]==f[x] for x in D)]
        for x in X:
            if all(any(all(e[i]==x[i] for i in T) for e in D) for T in I.combinations(range(n),2*r)): c2+=1; mal+=len({l[x] for l in V})>1
print('T2: casillas con todos los patrones vistos',c2,'no forzadas',mal)

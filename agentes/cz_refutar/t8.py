"""8: comprobacion exhaustiva del certificado tipo H (rival de cz_h116). Para cada candidato se ejecuta rival() con cota N y luego
se recorren TODAS las maquinas de N estados de la familia y se cuentan las que cumplen el historial sin ser equivalentes.
Uso: t8.py H116 CZ_H116 n N formas muestra"""
import sys,itertools,random,time
H,A,n,N,fam,mu=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6]);sys.path.insert(0,H);sys.path.insert(0,A)
from isolated import bootstrap
from rival import rival
from compact import optimize
g,_=bootstrap()
L=[chr(65+i) for i in range(N)]
op={'lineal':['x']+['x'+c for c in L]+[c+'x' for c in L],
    'doble':['x']+['x'+c for c in L]+[c+'x' for c in L]+[a+'x'+b for a in L for b in L]}[fam]
filas=list(itertools.product(range(len(op)),repeat=n));total=len(filas)**N
R=[[ [(-1 if c=='x' else ord(c)-65) for c in op[k]] for k in f] for f in filas]
def out(m,w):
    memo={}
    def v(q,i):
        if i==len(w):return ()
        k=(q,i);z=memo.get(k)
        if z is None:
            r=[]
            for c in m[q][w[i]]:
                if c<0:r.append(i)
                else:r+=v(c,i+1)
            z=memo[k]=tuple(r)
        return z
    return v(0,0)
def equiv(a,b):
    vis={(0,0)};q=[(0,0)]
    for x,y in q:
        for t in range(n):
            u,v=a[x][t],b[y][t]
            if len(u)!=len(v) or any((c<0)!=(d<0) for c,d in zip(u,v)):return False
            for c,d in zip(u,v):
                if c>=0 and (c,d) not in vis:vis.add((c,d));q.append((c,d))
    return True
rng=random.Random(8800008+n*10+N);t0=time.time();res={'H':[0,0,0],'W':[0,0,0]};cand=[]
while len(cand)<mu:cand.append([R[rng.randrange(len(R))] for _ in range(N)])
hist=[]
for m in cand:
    q=lambda w:out(m,w)
    d,h,_,_=rival(g,n,q,bound=N);c,hc=optimize(g,n,q,bound=N,walk=True)
    assert d['status']=='ready' and c['status']=='ready',(d['status'],c['status'])
    hist.append((m,h,hc))
def cuenta(nom,k):
    sup=mal=0;pal=0
    for z in hist:
        m,h=z[0],z[k];W=sorted(h,key=lambda w:(-len(w),w));pal+=len(W)
        ref=[tuple(h[w]) for w in W]
        for r in itertools.product(R,repeat=N):
            for w,y in zip(W,ref):
                if out(r,w)!=y:break
            else:
                sup+=1
                if not equiv(m,r):
                    mal+=1
                    if mal<3:print('CONTRAEJEMPLO',m,r,h)
    print('familia',fam,'etiquetas',n,'N',N,'maquinas',total,'| plan',nom,'| candidatos',len(hist),'palabras',pal,'| cumplen el historial',sup,'| NO equivalentes',mal,'| %.0f s'%(time.time()-t0),flush=True)
cuenta('H',1);cuenta('compacto',2)

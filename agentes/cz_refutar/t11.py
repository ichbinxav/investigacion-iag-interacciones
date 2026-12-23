"""11: plan antiguo + comprobacion al ejecutarlo (idea de cz_h74) con planes largos. Todo propio.
Mundo latente k estados x 4 acciones; mundo nuevo con c copias barajadas por estado y m transiciones latentes cambiadas.
Colores: meta unica o tres colores. Firma: colores a dos pasos. Uso: t11.py pares"""
import sys,random,collections
import numpy as np
W=int(sys.argv[1])
def bfsatras(f,o,g):
    k=len(o);pre=[[] for _ in range(k)]
    for a in range(4):
        for x in range(k):pre[f[a][x]].append((x,a))
    d={x:0 for x in range(k) if o[x]==g};sig={};q=collections.deque(d)
    while q:
        y=q.popleft()
        for x,a in pre[y]:
            if x not in d:d[x]=d[y]+1;sig[x]=a;q.append(x)
    return d,sig
def mundo(r,kind,k):
    if kind=='azar':f=[[r.randrange(k) for _ in range(k)] for _ in range(4)]
    else:
        w=int(k**.5);f=[[max(0,min(w-1,j%w+dx))+w*max(0,min(w-1,j//w+dy)) for j in range(k)] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))]
    return f
def ensayo(seed,kind,k,meta,m,c=16):
    r=random.Random(seed);f=mundo(r,kind,k)
    if meta=='unica':o=[2]*k;o[r.randrange(k)]=0;G=(0,)
    else:o=[r.randrange(3) for _ in range(k)];G=(0,1,2)
    pol={g:bfsatras(f,o,g) for g in G}
    def plan(s,g):
        d,sg=pol[g];w=[]
        if s not in d:return None
        while d[s]:a=sg[s];w.append(a);s=f[a][s]
        return w
    f2=[x[:] for x in f];cel=r.sample([(a,x) for a in range(4) for x in range(k)],m)
    for a,x in cel:f2[a][x]=r.choice([y for y in range(k) if y!=f[a][x]])
    # copias: el estado nuevo (x,copia) solo se distingue por su color; la firma no ve la copia, asi que basta trabajar en el latente
    firma=lambda f,x:(o[x],)+tuple(z for a in range(4) for y in (f[a][x],) for z in (o[y],*(o[f[b][y]] for b in range(4))))
    src={}
    for s in range(k):src.setdefault(firma(f,s),[]).append(s)
    nuevo={g:bfsatras(f2,o,g) for g in G};v=[]
    for _ in range(50):
        x=r.randrange(k);g=r.choice(G);d=nuevo[g][0].get(x)
        if d is None:continue
        wi=plan(x,g);zi=x
        for a in wi or []:zi=f2[a][zi]
        ident=int(wi is not None and o[zi]==g);iopt=int(ident and len(wi)==d)
        cand=src.get(firma(f2,x));w=plan(cand[-1],g) if cand else None   # como el original: gana el ultimo con esa firma
        if w is None:v.append((d,0,0,0,0,ident,iopt));continue
        z=x;roto=0
        for a in w:z=f2[a][z]
        ok=o[z]==g;roto=(not ok) and z not in nuevo[g][0]
        v.append((d,int(ok),int(ok and len(w)==d),int(roto),int(not ok),ident,iopt))
    return v
g=np.random.default_rng(8800011);print('pares por fila',W)
print('mundo | meta | cambios | pasos optimos medios | reutilizado % [IC] | optimo entre reutilizados % | plan fallido % | tras fallar, meta inalcanzable (% de fallos) || solo planes de >=6 pasos: n, reutilizado %, optimo % || POSTERIOR origen conocido: reutilizado %, optimo %')
for kind,k,meta,ms in (('azar',16,'tres',(1,)),('azar',64,'unica',(1,4,16)),('azar',256,'unica',(1,4,16)),('rejilla',225,'unica',(1,4,16)),('rejilla',225,'tres',(1,16))):
    for m in ms:
        E=[ensayo(8840000+i,kind,k,meta,m) for i in range(W)];E=[e for e in E if e]
        a=np.array([[len(e)]+[sum(t[j] for t in e) for j in range(7)] for e in E],float);ix=g.integers(0,len(E),(2000,len(E)));b=100*a[ix,2].sum(1)/a[ix,0].sum(1);s=a.sum(0)
        L=[t for e in E for t in e if t[0]>=6];rl=sum(t[1] for t in L);ol=sum(t[2] for t in L)
        print(f"{kind}{k} | {meta} | {m} | {s[1]/s[0]:.1f} | {100*s[2]/s[0]:.1f} [{np.quantile(b,.025):.1f}; {np.quantile(b,.975):.1f}] | {100*s[3]/max(1,s[2]):.1f} | {100*s[5]/s[0]:.1f} | {100*s[4]/max(1,s[5]):.1f} || {len(L)}, {100*rl/max(1,len(L)):.1f}, {100*ol/max(1,rl):.1f} || {100*s[6]/s[0]:.1f}, {100*s[7]/max(1,s[6]):.1f}",flush=True)

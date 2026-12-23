# Refutador de 35: codigo propio. Repite cifras y pone rivales fuertes (correlacion, error de un solo lado, tabla de parejas).
import itertools as I, numpy as np, sys, math
r=np.random.default_rng(777); n=12; X=((np.arange(4096)[:,None]>>np.arange(n))&1).astype(np.int8)
P=[np.zeros(4096,np.int8),np.ones(4096,np.int8)]+[X[:,i] for i in range(n)]
for k in (2,3):
    for S in I.combinations(range(n),k):
        s=X[:,S].sum(1); P+=[(s==k)*1,(s>0)*1,s%2]+([(s>=2)*1] if k==3 else [])
P=np.array(P).astype(np.int32); M=len(P); med=[i for i in range(M) if .2<P[i].mean()<.8]; op=dict(Y=np.bitwise_and,O=np.bitwise_or,X=np.bitwise_xor)
def cel(G,y):
    N=len(y); a=(G@y)/N; g=G.mean(1); h=y.mean(); return a,g,h
def punt(G,y):
    a,g,h=cel(G,y); I_=0
    for p,q in ((a,g*h),(g-a,g*(1-h)),(h-a,(1-g)*h),(1-g-h+a,(1-g)*(1-h))): I_=I_+np.where(p>1e-9,p*np.log2(np.maximum(p,1e-12)/np.maximum(q,1e-12)),0)
    c=abs(a-g*h)/np.sqrt(np.maximum(g*(1-g)*h*(1-h),1e-9)); return dict(acierto=(G==y).mean(1),info=I_,correl=c)
print('piezas',M)
for o,p,N in (('Y',.5,60),('Y',.3,120),('X',.5,240),('X',.3,60)):
    t=dict(acierto=0,info=0,correl=0)
    for _ in range(200):
        i=r.choice(med); x=r.choice(4096,N,replace=False); y=op[o](P[i,x],(r.random(N)<p)*1)
        for k,v in punt(P[:,x],y).items(): t[k]+=v.argmax()==i
    print('parte',o,p,N,{k:v/200 for k,v in t.items()})
for o in op:     # las dos mitades en el lenguaje
    t=dict(info=0,correl=0,un_lado=0); par=[]
    for _ in range(60):
        while 1:
            i,k=r.choice(med,2,replace=False); f=op[o](P[i],P[k]); m=(P==f).mean(1)
            if .1<f.mean()<.9 and m.max()<.95 and m.min()>.05: break
        x=r.choice(4096,80,replace=False); G=P[:,x]; y=f[x]
        def busca(c):
            for a in c:
                for q in op.values():
                    v=np.nonzero((q(G[a],G)==y).all(1))[0]
                    if len(v): return (q(P[a],P[v[0]])==f).mean()>.99
            return False
        s=punt(G,y)
        for q in ('info','correl'): t[q]+=busca(np.argsort(-s[q],kind='stable')[:5])
        # rival de libro: en "y" las dos partes cumplen g>=y; en "o", g<=y; en "o exclusivo", tabla de todas las h
        A=np.nonzero((G>=y).all(1))[0]; B=np.nonzero((G<=y).all(1))[0]; D={G[a].tobytes():a for a in range(M-1,-1,-1)}; hall=None; c=0
        for S,q in ((A,op['Y']),(B,op['O'])):
            for a,b in I.combinations(S,2):
                c+=1
                if hall is None and (q(G[a],G[b])==y).all(): hall=q(P[a],P[b])
        if hall is None:
            for a in range(M):
                b=D.get((G[a]^y).astype(np.int32).tobytes()); c+=1
                if b is not None: hall=P[a]^P[b]; break
        t['un_lado']+=hall is not None and (hall==f).mean()>.99; par.append(c)
    print('pareja',o,{k:round(v/60,2) for k,v in t.items()},'pruebas del rival, media',np.mean(par),'frente a 16380')
# T4 exacto: masa de tablas que pasan el liston, para una pieza
peor=0
for N in (8,20,40):
    for a in range(1,N):
        for b in range(1,N):
            for s in (0,2):
                m=0
                for j in range(max(0,a+b-N),min(a,b)+1):
                    inf=sum(p/N*math.log2(p*N/q) for p,q in ((j,a*b),(a-j,a*(N-b)),(b-j,(N-a)*b),(N-a-b+j,(N-a)*(N-b))) if p)
                    if N*inf>=3*math.log2(N+1)+s: m+=math.comb(a,j)*math.comb(N-a,b-j)/math.comb(N,b)
                peor=max(peor,m*2**s)
print('T4: mayor (prob*2^s), debe ser <=1:',peor)

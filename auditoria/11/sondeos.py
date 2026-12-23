"""Sondeos con matriz ortogonal para H90 (reglas de dos coordenadas) y rama h82 (reglas de una).
Uso: sondeos.py RUTA_H90 parte   (parte: mundos | triple | unaria)   Ver CRITERIO.txt"""
import sys,random,math
from itertools import product
sys.path.insert(0,sys.argv[1])
from agent import world,Meter,discover,apply

def cuerpo(n):
    if n==4:                      # GF(4): suma = xor
        mul=[[0]*4 for _ in range(4)]
        for a in range(4):
            for b in range(4):
                p=0
                for k in range(2):
                    if b>>k&1:p^=a<<k
                mul[a][b]=p^7 if p&4 else p
        return (lambda a,b:a^b),(lambda a,b:mul[a][b])
    assert n>1 and all(n%k for k in range(2,n)),'n debe ser primo o 4'
    return (lambda a,b:(a+b)%n),(lambda a,b:a*b%n)
def matriz(n,d,rng):
    """n*n estados: cada par de coordenadas ve cada par de valores exactamente una vez. Bloques de n: en cada bloque
    cada coordenada recorre sus n valores. Exige d<=n. Simbolos barajados por coordenada."""
    assert d<=n,'sin matriz lineal para d>n'
    s,m=cuerpo(n);P=[rng.sample(range(n),n) for _ in range(d)]
    return [[tuple(P[c][s(m(a,c),b)] for c in range(d)) for b in range(n)] for a in range(n)]

def par(ask,n,d,m,rng,confirma=True):
    """Regla y_i=F(x_i,x_j). n*n lecturas + como mucho ceil(log2(d-1))+2 si hay dependencia."""
    reglas=[];M=matriz(n,d,rng);filas=[x for b in M for x in b]
    for a in range(m):
        ys=[ask(x,a) for x in filas]
        cam={i for x,y in zip(filas,ys) for i in range(d) if x[i]!=y[i]}
        if len(cam)!=1:raise ValueError('identidad o varias coordenadas')
        i,=cam;T=[[] for _ in range(n)]
        for x,y in zip(filas,ys):T[x[i]].append((y[i],x))
        malos=[u for u in range(n) if len({v for v,_ in T[u]})>1]
        if not malos:reglas.append((i,None,[[T[u][0][0] for u in range(n)]]));continue
        L=T[malos[0]];v=[z for z,_ in L];va=max(set(v),key=lambda z:(v.count(z),-z))
        A=next(x for z,x in L if z==va);zb,B=next((z,x) for z,x in L if z!=va)
        def mix(sub):return ask(tuple(B[k] if k in sub else A[k] for k in range(d)),a)[i]
        cand=[k for k in range(d) if k!=i];pool=cand
        while len(pool)>1:
            h=pool[:len(pool)//2];pool=h if mix(h)==zb else pool[len(pool)//2:]
        j=pool[0]
        if confirma and (mix([j])!=zb or mix([k for k in cand if k!=j])!=va):raise ValueError('depende de mas de dos')
        t=[[None]*n for _ in range(n)]
        for x,y in zip(filas,ys):t[x[j]][x[i]]=y[i]
        reglas.append((i,j,t))
    for (x,a),y in ask.log.items():
        if apply(reglas[a],x)!=y:raise ValueError('observacion incompatible')
    return reglas

def una(ask,n,d,m,estados):
    """Regla y_i=t(x_i) a partir de una lista de estados; avisa si se contradice."""
    r=[]
    for a in range(m):
        ys=[(x,ask(x,a)) for x in estados];cam={i for x,y in ys for i in range(d) if x[i]!=y[i]}
        if len(cam)!=1:raise ValueError('efecto ambiguo')
        i,=cam;t=[None]*n
        for x,y in ys:
            if t[x[i]] not in (None,y[i]):raise ValueError('interaccion')
            t[x[i]]=y[i]
        r.append((i,None,[t]))
    return r
def wil(k,N):
    p=k/N;z=1.96;c=(p+z*z/2/N)/(1+z*z/N);h=z*math.sqrt(p*(1-p)/N+z*z/4/N/N)/(1+z*z/N);return '%5.1f %% [%.1f; %.1f]'%(100*p,100*max(0,c-h),100*(c+h))
def silencio(f,S,act,m=1):
    M=Meter(act)
    try:r=f(M)
    except ValueError:return 0,M.calls,None
    mal=[x for x in S if apply(r[0],x)!=act(x,0)];return (1 if mal else 0),M.calls,(r,mal)

def VIOL(tipo,n,d,r):
    i,j,k=r.sample(range(d),3);b,e=r.randrange(n),r.randrange(n);c=r.randrange(1,n)
    t=r.sample(range(n),n)
    while all(t[u]==u for u in range(n)):t=r.sample(range(n),n)
    F={z:r.randrange(n) for z in product(range(n),repeat=3)};pt=tuple(r.randrange(n) for _ in range(d))
    g={'doble puerta sobre permutacion':lambda x:(t[x[i]]+c)%n if x[j]==b and x[k]==e else t[x[i]],
       'doble puerta sobre identidad':lambda x:(x[i]+c)%n if x[j]==b and x[k]==e else x[i],
       'suma de dos (x_j+x_k=b)':lambda x:(t[x[i]]+c)%n if (x[j]+x[k])%n==b else t[x[i]],
       'tabla de tres al azar':lambda x:F[x[i],x[j],x[k]],
       'un solo estado distinto':lambda x:(t[x[i]]+c)%n if x==pt else t[x[i]],
       'una puerta (x_j=b)':lambda x:c if x[j]==b else t[x[i]],
       'una puerta, tabla al azar':lambda x:F[x[i],x[j],0]}[tipo]
    return lambda x,a:x[:i]+(g(x),)+x[i+1:]

parte=sys.argv[2]
if parte=='mundos':
    for base,W in ((710000,30),(11000000,60)):
        for kind,n,d in [('ind',7,3),('ind',5,4),('pairs',4,4),('chain',4,4)]:
            q=p=lb=0
            for s in range(base,base+W):
                act,_,m=world(s,n,d,kind);S=list(product(range(n),repeat=d));lb+=m*n*n
                A=Meter(act);discover(A,n,d,m);p+=len(A.log)
                B=Meter(act);R=par(B,n,d,m,random.Random(s));q+=len(B.log)
                assert all(apply(R[a],x)==act(x,a) for a in range(m) for x in S)
            print(base,kind,n,d,'publicado',p,'matriz',q,'cota n^2',lb,'exceso publicado %.2f %% matriz %.2f %%'%(100*(p/lb-1),100*(q/lb-1)),'todas las transiciones correctas')
elif parte=='triple':
    N=int(sys.argv[3])
    for n,d in ((4,4),(5,4),(7,3)):
        S=list(product(range(n),repeat=d));print('\nn',n,'d',d,'acciones por clase',N)
        for tipo in ('doble puerta sobre permutacion','doble puerta sobre identidad','suma de dos (x_j+x_k=b)','tabla de tres al azar','un solo estado distinto'):
            c={k:0 for k in ('pub','pub+4','pub+16','pub=gasto','mat-sin','mat','mat+16')};qp=qm=0
            for s in range(N):
                r=random.Random(11000000+s);act=VIOL(tipo,n,d,r);rr=random.Random(s)
                a,g,z=silencio(lambda M:discover(M,n,d,1),S,act);b,h,w=silencio(lambda M:par(M,n,d,1,random.Random(s)),S,act);qp+=g;qm+=h
                c['mat-sin']+=silencio(lambda M:par(M,n,d,1,random.Random(s),False),S,act)[0];c['pub']+=a;c['mat']+=b
                def pasa(mal,k):
                    mal=set(mal);return all(rr.choice(S) not in mal for _ in range(k))
                if a:
                    for k,nom in ((4,'pub+4'),(16,'pub+16'),(max(0,h-g),'pub=gasto')):c[nom]+=pasa(z[1],k)
                if b:c['mat+16']+=pasa(w[1],16)
            print(tipo,'| lecturas pub %.1f mat %.1f |'%(qp/N,qm/N),' | '.join(f'{k} {wil(v,N)}' for k,v in c.items()))
else:
    N=int(sys.argv[3])
    for n,d in ((7,3),(5,4)):
        S=list(product(range(n),repeat=d));O=(0,)*d;ejes=[O]+[O[:i]+(v,)+O[i+1:] for i in range(d) for v in range(1,n)]
        def est(nom,s):
            if nom=='publicado':return ejes
            if nom=='diagonal':return [(v,)*d for v in range(n)]
            M=matriz(n,d,random.Random(s));return M[0]+(M[1] if nom=='dos vueltas' else [])
        # mundos correctos: reconstruccion completa
        for s in range(11000000,11000000+60):
            act,_,m=world(s,n,d,'ind')
            for nom in ('publicado','diagonal','dos vueltas'):
                R=una(Meter(act),n,d,m,est(nom,s));assert all(apply(R[a],x)==act(x,a) for a in range(m) for x in S)
        print('\nn',n,'d',d,'mundos validos 60/60 correctos; lecturas por mundo',{k:3*d*len(est(k,1)) for k in ('publicado','diagonal','una vuelta','dos vueltas')})
        for tipo in ('una puerta (x_j=b)','una puerta, tabla al azar','doble puerta sobre permutacion','suma de dos (x_j+x_k=b)','un solo estado distinto'):
            c={}
            for nom in ('publicado','diagonal','una vuelta','dos vueltas'):
                c[nom]=sum(silencio(lambda M:una(M,n,d,1,est(nom,s)),S,VIOL(tipo,n,d,random.Random(11000000+s)))[0] for s in range(N))
            print(tipo,' | '.join(f'{k} {wil(v,N)}' for k,v in c.items()))

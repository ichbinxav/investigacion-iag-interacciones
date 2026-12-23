import sys,os,itertools,random,math,numpy as np
sys.dont_write_bytecode=True
out=open('comprueba.txt','w')
def p(*a): print(*a,flush=True); print(*a,file=out,flush=True)
# 1. Rivest frente a regla de la derecha (escrito aparte), y profundidad optima hasta n=9 ya comprobada en dudas_novedad
def regla(x,w):
    n=len(x);v=[None]*n;L=[]
    for s in range(n-w+1):
        while 0 not in v[s:s+w]:
            libres=[i for i in range(s,s+w) if v[i] is None]
            if not libres:return L
            v[libres[-1]]=x[libres[-1]];L.append(libres[-1])
    return L
def riv(x,w):
    r=i=j=0;L=[]
    while i+j<w and r+w<=len(x):
        q=r+w-j-1;L.append(q)
        if x[q]:j+=1
        else:r,i,j=r+w-j,j,0
    return L
mal=mf=tot=0
for w in range(1,7):
    for n in range(w,14):
        M=0
        for x in itertools.product((0,1),repeat=n):
            a=regla(x,w);mal+=a!=riv(x,w);tot+=1;M=max(M,len(a))
        t=n%(w+1);mf+=M!=(n if t in(0,w) else n-t)
p('1. Rivest: cadenas',tot,'secuencias distintas',mal,'maximos fuera de la formula',mf)
# 2. A2 de huecos: coste minimo de completar un historial, por programa entero
from scipy.optimize import milp,LinearConstraint,Bounds
rng=random.Random(1);mal=0;N=300
for _ in range(N):
    n=rng.randint(2,8);B=rng.randint(1,n);d=rng.randint(1,5);x=[rng.random()<.35 for _ in range(n)]
    Q=[(a,b) for a in range(n) for b in range(a+1,min(n,a+B)+1)]
    def test(q):
        u=[i for i in range(*q) if x[i]];return u if len(u)==1 else [] if u else list(range(*q))
    H=[rng.choice(Q) for _ in range(rng.randint(0,8))];c=[0]*n
    for q in H:
        for i in test(q):c[i]+=1
    r=[max(0,d-a) for a in c];A=np.zeros((n,len(Q)))
    for k,q in enumerate(Q):
        for i in test(q):A[i,k]=1
    s=milp(np.ones(len(Q)),constraints=LinearConstraint(A,r,np.inf),integrality=np.ones(len(Q)),bounds=Bounds(0,np.inf))
    t=0;E={}
    ult=-1
    for i in range(n):
        if x[i]:t+=r[i]+E.get(i-1,0) if i-1>ult else r[i];ult=i;E={}
        else:
            E[i]=max(E.get(i-1,0),E.get(i-B,0)+r[i])
    if ult<n-1:t+=E[n-1]
    mal+=round(s.fun)!=t
p('2. A2: casos',N,'fallos',mal)
# 3. XXXIII: relecturas frente a la esperanza y varianza EXACTAS (P=0) y esperanza exacta con P>0
os.chdir('../dudas_huecos');sys.path.insert(0,'.')
from xxxiii_regla import S,T
lg=math.lgamma;n=128
def C(a,b):return -math.inf if b<0 or b>a else lg(a+1)-lg(b+1)-lg(a-b+1)
def pr(P,s,j): # un grupo evita los j ceros dados, o toca algun positivo: 1-P(contiene alguno de j ceros y evita positivos)
    ev=math.exp(C(n-P,s)-C(n,s)) if s<=n-P else 0
    ev2=math.exp(C(n-P-j,s)-C(n,s)) if s<=n-P-j else 0
    return 1-(ev-ev2)
for f in S:
    X=S[f][:len(T[f])*n].reshape(-1,n);G={}
    for r,v in zip(T[f],X):
        P=int(v.sum());m=r[1];s=(r[5]-r[4]+m)//m
        if s==n:continue
        p1=pr(P,s,1)**m;p2=pr(P,s,2)**m;N0=n-P
        g=G.setdefault('P=0' if P==0 else 'P 1-7' if P<8 else 'P 8-63' if P<64 else 'P>=64',[0,0,0.,0.]);g[0]+=1;g[1]+=r[4]-m-P;g[2]+=N0*p1;g[3]+=N0*p1*(1-p1)+N0*(N0-1)*(p2-p1*p1)
    p('3.',f,{k:(a,'ceros releidos',b,'esperados',round(c,1),'z',round((b-c)/max(v,1e-9)**.5,2)) for k,(a,b,c,v) in sorted(G.items())})
# 4. Votos: 39 o 38
os.chdir('..');z=np.load('../datos/votos.npz');V=np.split(z['voto'].astype(int),np.cumsum(z['n'])[:-1])
F={}
for tope in (40,50,999):
    e1=e2=nl=0;ids=[]
    for q,v in enumerate(V):
        c=[0]*10
        for t,a in enumerate(v,1):
            c[a]+=1;o=sorted(c)
            if o[-1]-o[-2]>=3 or t==tope:break
        else:nl+=1
        y=c.index(max(c));fin=np.bincount(v,minlength=10);e1+=fin[y]!=fin.max();e2+=y!=fin.argmax()
        if fin[y]!=fin.max():ids.append(q)
    p('4. ventaja 3, tope',tope,': fallos con empate aceptado',e1,', con referencia de menor indice',e2,', sin llegar a ventaja 3 en todo el panel',nl)

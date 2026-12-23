import numpy as np, json, time, itertools
from scipy.stats import beta, norm
from sklearn.datasets import load_digits, load_sample_images
t0=time.time(); N=128; C=.2; RU=.02; DER=.04
# 1) minimalidad comprobada por fuerza bruta en casos pequenos: caja (s,s) en n x n; caja (s,D) en n x T
def minimo(A,B,a,b):
    cajas=[sum(1<<((i+x)*B+j+y) for x in range(a) for y in range(b)) for i in range(A-a+1) for j in range(B-b+1)]
    for k in range(1,A*B+1):
        for c in itertools.combinations(range(A*B),k):
            m=sum(1<<q for q in c)
            if all(m&q for q in cajas): return k
fb=[(A,B,a,b,minimo(A,B,a,b),(A//a)*(B//b)) for A,B,a,b in [(3,3,2,2),(4,4,2,2),(5,5,2,2),(5,5,3,3),(6,4,2,2),(6,5,3,2),(5,4,2,3),(6,6,3,3),(4,3,1,2)]]
R=dict(fuerza_bruta=fb); assert all(f[4]==f[5] for f in fb); print(fb,time.time()-t0,flush=True)
dig=load_digits(); p=np.random.default_rng(0).permutation(len(dig.images)); AJ,EX=p[:900],p[900:]
F=[i.mean(2)/255 for i in load_sample_images().images]
def escena(r,tipo,ids):
    f=F[r.integers(2)]; y,x=r.integers(f.shape[0]-N),r.integers(f.shape[1]-N); bg=.3+.35*f[y:y+N,x:x+N]; o=np.zeros((N,N))
    if tipo=='digito':
        g=np.kron(dig.images[r.choice(ids)]/16,np.ones((8,8))); a,b=r.integers(0,N-63,2); o[a:a+64,b:b+64]=.4*g
    elif tipo in('min8','min5'):
        s=int(tipo[3:]); a,b=r.integers(0,N-s+1,2); o[a:a+s,b:b+s]=C*r.choice([-1,1])
    elif tipo=='bandas':   # cuadrado 8x8 con +C pegado a otro 8x8 con -C
        a,b=r.integers(0,N-7),r.integers(0,N-15); q=r.choice([-1,1]); o[a:a+8,b:b+8]=C*q; o[a:a+8,b+8:b+16]=-C*q
        if r.random()<.5: o=o.T
    luz=1+DER*np.sin(2*np.pi*r.random()); return bg,(bg+o)*luz
MENU=[('punto',k) for k in (8,12,16,24,32,64)]+[('suma',k) for k in (8,16,32,64)]
def pos(k): return np.arange(k-1,N,k) if N//k*k==N else np.arange(k//2,N,k)
def coste(m): return len(pos(m[1]))**2 if m[0]=='punto' else (N//m[1])**2
def puntua(sem,n,tipo,ids):   # estadistico maximo de cada configuracion, tras releer (minimo de dos lecturas independientes)
    r=np.random.default_rng(sem); S=np.zeros((len(MENU),n))
    for i in range(n):
        bg,v=escena(r,tipo,ids); d=[np.abs]; e=v-bg; z=[e+r.normal(0,RU,e.shape) for _ in (0,1)]
        for j,(t,k) in enumerate(MENU):
            q=[(w[np.ix_(pos(k),pos(k))] if t=='punto' else w.reshape(N//k,k,N//k,k).mean((1,3))) for w in z]
            S[j,i]=np.minimum(abs(q[0]),abs(q[1])).max()
    return S
def ucb(k,n,a): return 1. if k>=n else float(beta.ppf(1-a,k+1,n-k))
PER=[1,2,5,10,20,25,30,40]; UM=np.round(np.arange(.02,.2,.005),3); na=3000
A=puntua(1,na,'digito',AJ); V=puntua(2,1000,'vacio',AJ); print('ajuste',time.time()-t0,flush=True)
fase=np.random.default_rng(3).random(na); M=len(MENU)*len(PER)*len(UM); cand=[]
for j,m in enumerate(MENU):
    for P in PER:
        for u in UM:
            fallo=((A[j]<=u)|(fase*P>=20)).sum()
            if ucb(int(fallo),na,.05/M)<=.01 and (V[j]>u).mean()<=.01: cand.append((coste(m)/P,-u,j,P))
c=min(cand); riv=dict(tipo=MENU[c[2]],periodo=c[3],umbral=-c[1],conv_por_fot=c[0]); cer=dict(tipo=('punto',8),periodo=20,umbral=.1,conv_por_fot=256/20)
cp=min(x for x in cand if MENU[x[2]][0]=='punto'); rivp=dict(tipo=MENU[cp[2]],periodo=cp[3],umbral=-cp[1],conv_por_fot=cp[0])
sus=dict(tipo=('suma',8),periodo=20,umbral=.1,conv_por_fot=256/20)
R.update(certificado=cer,rival=riv,rival_solo_puntos=rivp,leer_todo=N*N,leer_todo_cada20=N*N/20,candidatas=len(cand),probadas=M)
ne=3000; E={}
for h,(t,n) in enumerate([('digito',ne),('min8',ne),('bandas',ne),('min5',ne),('vacio',ne)]):
    S=puntua(100+h,n,t,EX); f=np.random.default_rng(200+h).random(n)
    for nom,g in dict(certificado=cer,rival=riv,rival_solo_puntos=rivp,suma8_mismo_coste=sus).items():
        s=S[MENU.index(tuple(g['tipo']))]; k=int((s>g['umbral']).sum()) if t=='vacio' else int(((s<=g['umbral'])|(f*g['periodo']>=20)).sum())
        E.setdefault(t,{})[nom]=dict(falsas_alarmas=k,n=n) if t=='vacio' else dict(fallos=k,n=n,pct=round(100*k/n,2),cota95=round(100*ucb(k,n,.05),2))
R['examen']=E
m=C*(1-DER)-.65*DER; R['cota_fallo_por_objeto_pct']=round(200*norm.cdf((.1-m)/RU),4); R['cota_falsa_por_barrido']=256*(2*norm.sf((.1-.65*DER)/RU))**2
R['segundos']=round(time.time()-t0,1); json.dump(R,open('resultado.json','w'),indent=1,default=lambda o:o.item()); print(json.dumps(R,default=lambda o:o.item()))

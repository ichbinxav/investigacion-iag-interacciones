import json, random, itertools, time
t0=time.time()
INF=float('inf')
def margen(x): return x-1 if x>=1 else -x      # pasos en que el estado sigue seguro (umbral 0,5; cambio maximo 1)
def corre(S,K,c,lam=1.0,modo='presupuesto'):
    """S[t][i] enteros, |cambio|<=1. Devuelve Q, L, lecturas."""
    n=len(c); cad=[-1]*n; est=[0]*n; ult=[None]*n; val=[0]*n
    res=list(c); Q=0; L=0.0; lect=0; previa=1
    for t,x in enumerate(S):
        def lee(i):
            nonlocal Q,lect
            est[i]=1 if x[i]>=1 else 0; cad[i]=t+margen(x[i]); ult[i]=t; val[i]=x[i]; res[i]=c[i]; Q+=c[i]; lect+=1
        if modo=='propia':
            for i in range(n):
                if cad[i]<t: lee(i)
            continue
        pend=[]
        while True:
            U=[i for i in range(n) if cad[i]<t]
            p=K-sum(1 for i in range(n) if cad[i]>=t and est[i])
            q=n-K+1-sum(1 for i in range(n) if cad[i]>=t and not est[i])
            if p<=0 or q<=0: verdad=p<=0; break
            y=min(res[i] for i in U)
            if y>0:
                for i in U: res[i]-=y
                pend.append((y,p,q))
            if modo=='todo':
                for i in U: lee(i)
                for i in range(n):
                    if ult[i]!=t: lee(i)
                continue
            C=U if modo=='libre' else [i for i in U if res[i]==0]
            sg=1 if previa else -1
            lee(max(C,key=lambda i:(INF if ult[i] is None else sg*val[i]*lam**(t-ult[i]))/c[i]))
        assert verdad==(sum(v>=1 for v in x)>=K)
        previa=verdad
        L+=sum(y*(p if verdad else q) for y,p,q in pend)
    return Q,L,lect
def optimo(S,K,c):
    n=len(c); est={(-1,)*n:0}
    subs=[s for r in range(n+1) for s in itertools.combinations(range(n),r)]
    for t,x in enumerate(S):
        v=sum(a>=1 for a in x)>=K; m=K if v else n-K+1; nu={}
        for e,g in est.items():
            for s in subs:
                f=list(e)
                for i in s: f[i]=t
                if sum(1 for i in range(n) if f[i]>=0 and (x[i]>=1)==v and f[i]+margen(S[f[i]][i])>=t)>=m:
                    f=tuple(f); h=g+sum(c[i] for i in s)
                    if h<nu.get(f,INF): nu[f]=h
        est=nu
    return min(est.values())
def senal(r,n,T,tope,persist):
    x=[r.randint(-tope,tope) for _ in range(n)]; d=[r.choice([-1,0,1]) for _ in range(n)]; S=[]
    for _ in range(T):
        S.append(tuple(x))
        for i in range(n):
            if r.random()>persist: d[i]=r.choice([-1,0,1])
            x[i]=max(-tope,min(tope,x[i]+d[i]))
    return S
out={}
# 1. casos pequenos
fallos=[]; N=0; peor=0; gana=0
for k in range(260):
    r=random.Random(k); n=r.choice([2,3,3]); T=7 if n==3 else 10
    K=r.randint(1,n); c=[r.choice([1,2,3]) if k%2 else 1 for _ in range(n)]; S=senal(r,n,T,3,r.choice([0,.6,.9]))
    o=optimo(S,K,c); M=max(K,n-K+1)
    for modo in ('presupuesto','libre'):
        Q,L,_=corre(S,K,c,.9,modo); N+=1
        ok=L<=o+1e-9 and o<=Q+1e-9 and (modo=='libre' or Q<=M*L+1e-9)
        if not ok: fallos.append((k,modo,Q,L,o,M))
        if modo=='presupuesto': peor=max(peor,Q/o); gana+=(L==o)
out['pequenos']=dict(pruebas=N,fallos=fallos,peor_Q_OPT=peor,casos_L_igual_OPT=gana,de=260); print(out,time.time()-t0,flush=True)
# 2. adversario (una sola necesidad, K=1; el ultimo sensor preguntado es el ganador)
adv={}
for n in (2,4,8):
    H=6; cad=-1; Q=0; F=200
    # en cada fase (duracion H) los no ganadores estan en 0 (caducan al paso siguiente) y el ganador en H
    for f in range(F): Q+=n
    adv[n]=dict(Q=Q,OPT_cota=F,cociente=Q/F)
out['adversario_cuenta']=adv
# adversario al azar: ganador uniforme en cada fase, senal real y verificable
az={}
for n in (4,8):
    r=random.Random(5); H=12; F=60; S=[]; w=0; cur=[H]+[0]*(n-1)
    ganadores=[0]
    for f in range(F):
        g=r.randrange(n)
        for s in range(H):
            S.append(tuple(cur))
            for i in range(n):
                if i==g: cur[i]=min(H,cur[i]+1) if i!=w else H
                elif i==w: cur[i]=max(0,cur[i]-1)
        w=g
    Q,L,_=corre(S,1,[1]*n,1.0,'presupuesto'); az[n]=dict(Q=Q,L=L,OPT_max=F,cociente_min=Q/F,cota_teorica_azar=(n+1)/2)
out['adversario_azar']=az; print(az,time.time()-t0,flush=True)
# 3. utilidad
n=8;T=1500;c=[1]*n; ex={}
def periodo(S,K):
    # el mayor periodo de lectura completa cuya respuesta mantenida no falla nunca (elegido a posteriori)
    a=[sum(v>=1 for v in x)>=K for x in S]; b=1
    for P in range(1,60):
        if all(a[t]==a[t-t%P] for t in range(len(S))): b=P
        else: break
    return n*((len(S)+b-1)//b)
for persist,tope in ((.0,20),(.9,20)):
  aj=[senal(random.Random(s),n,T,tope,persist) for s in range(6)]
  te=[senal(random.Random(s),n,T,tope,persist) for s in range(100,110)]
  for K in (1,4,8):
    f={}
    for modo in ('presupuesto','libre'):
        lam=min((1,.98,.9),key=lambda l:sum(corre(S,K,c,l,modo)[0] for S in aj))
        R=[corre(S,K,c,lam,modo) for S in te]
        f[modo]=dict(lam=lam,Q=sum(a[0] for a in R),L=sum(a[1] for a in R),LQ=[round(a[1]/a[0],3) for a in R])
    for modo in ('todo','propia'): f[modo]=sum(corre(S,K,c,1,modo)[0] for S in te)
    f['periodo']=sum(periodo(S,K) for S in te); f['leer_todo']=n*T*10
    ex[f'persist{persist}_K{K}']=f; print(persist,K,f,round(time.time()-t0,1),flush=True)
    out['utilidad']=ex; json.dump(out,open('resultados.json','w'),indent=1)
# 4. romper: dos sensores identicos, K=2 : leer uno bastaria
S=[(5,5)]*4
out['ligados']=dict(L=corre(S,2,[1,1])[1],OPT_real=1); print(out['ligados'])
json.dump(out,open('resultados.json','w'),indent=1)

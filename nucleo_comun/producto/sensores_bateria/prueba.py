import math, random, json, time
t0=time.time(); H=10; N=7*8640; A,TAU,U=30.,600.,8.
out=open('resultados.jsonl','w')
def log(**k): s=json.dumps(k,ensure_ascii=False); print(s); out.write(s+'\n'); out.flush()
def senal(tipo,sem,tau=TAU,amb=22.):
    r=random.Random(f'{tipo}-{sem}'); a=math.exp(-H/tau); T=4.; on=True; puerta=0; f=[]
    cons={'tranquila':4.,'puerta':4.,'justa':6.3,'averia':4.}[tipo]; pp={'tranquila':3,'puerta':40,'justa':6,'averia':6}[tipo]/8640
    ini=r.randrange(N//2,N-8640) if tipo=='averia' else N+1
    for i in range(N):
        if T>cons+1: on=True
        if T<cons-1: on=False
        if puerta>0: puerta-=1
        elif r.random()<pp: puerta=r.randint(2,18)
        E=amb if (puerta or ini<=i<ini+1000) else (-8. if on else 12.)
        T=E+(T-E)*a; f.append(T)
    return f
def phi(x): return 0. if x>=U else TAU*math.log((A-x)/(A-U))
def salto(x,D): return max(1,int((phi(x)+D)/H+1e-9))
def recorre(y,paso):
    i=0; s=[]
    while i<len(y): s.append(i); i+=paso(y[i])
    return s
def minimo(y,D):                       # mínimo a posteriori: elegir siempre la lectura alcanzable que llega más lejos
    n=1; fin=salto(y[0],D); i=1; mejor=fin
    while fin<len(y):
        while i<=fin: mejor=max(mejor,i+salto(y[i],D)); i+=1
        n+=1; fin=mejor
    return n
def tarde(f,s,D):                      # superaciones de duración>=D no vistas a tiempo
    S=set(s); mal=tot=0; i=0; d=D//H
    while i<len(f):
        if f[i]>=U:
            j=i
            while j<len(f) and f[j]>=U: j+=1
            if j-i>d and i+d<len(f): tot+=1; mal+=not any(k in S for k in range(i,i+d+1))
            i=j
        else: i+=1
    return mal,tot
tipos=['tranquila','puerta','justa','averia']
aj={t:[senal(t,s) for s in (0,1)] for t in tipos}; ex={t:[senal(t,s) for s in range(10,15)] for t in tipos}
def escal(c,D):                        # c: cortes crecientes de temperatura; cada tramo usa el salto seguro de su extremo caliente
    v=[salto(x,D) for x in c]; b=max(1,D//H)
    def p(x):
        for q,w in zip(c,v):
            if x<=q: return w
        return b
    return p
G=[2.5+.25*k for k in range(22)]
for D in (10,60,300):
    for t in tipos:
        c2=min(((sum(len(recorre(f,escal((a,),D))) for f in aj[t]),(a,)) for a in G))[1]
        c3=min(((sum(len(recorre(f,escal((a,b),D))) for f in aj[t]),(a,b)) for a in G[::2] for b in G[::2] if a<b))[1]
        r=dict(fijo=0,dos=0,tres=0,nuestra=0,minimo=0); iguales=0; mal=tot=0
        for f in ex[t]:
            s=recorre(f,lambda x:salto(x,D)); m=minimo(f,D); iguales+=len(s)==m
            r['fijo']+=len(recorre(f,lambda x:max(1,D//H))); r['dos']+=len(recorre(f,escal(c2,D))); r['tres']+=len(recorre(f,escal(c3,D)))
            r['nuestra']+=len(s); r['minimo']+=m; a,b=tarde(f,s,D); mal+=a; tot+=b
        log(que='lecturas',D=D,tipo=t,cortes=[c2,c3],iguales=f'{iguales}/5',tardias=f'{mal}/{tot}',**r)
# ruido acotado e=0.2: cota superior y+e; alcance = máximo de los alcances vistos
for D in (10,60,300):
    n=m=mal=tot=0; e=.2
    for t in tipos:
        for k,f in enumerate(ex[t][:2]):
            r=random.Random(k); y=[x+r.uniform(-e,e)+e for x in f]; s=[0]; al=salto(y[0],D)
            while al<len(y): s.append(al); al=max(al+1,al+salto(y[al],D))
            n+=len(s); m+=minimo(y,D); a,b=tarde(f,s,D); mal+=a; tot+=b
    log(que='ruido',D=D,nuestra=n,minimo=m,tardias=f'{mal}/{tot}')
# hipótesis falsa
for nom,kw in (('sonda_x3',dict(tau=200.)),('ambiente45',dict(amb=45.)),('ambas',dict(tau=200.,amb=45.))):
    for D in (10,60,300):
        mal=tot=mf=0
        for t in tipos:
            for s in (10,11):
                f=senal(t,s,**kw); a,b=tarde(f,recorre(f,lambda x:salto(x,D)),D); mal+=a; tot+=b
                mf+=tarde(f,recorre(f,lambda x:max(1,D//H)),D)[0]
        log(que='hipotesis_falsa',caso=nom,D=D,tardias=f'{mal}/{tot}',tardias_fijo=mf)
# curva +-0.5 mantenida en el receptor, muestreada cada 60 s
eps=.5
for t in tipos:
    a=b=c=0
    for f in ex[t]:
        y=f[::6]; v=None
        for x in y:
            if v is None or abs(x-v)>eps: v=x; a+=1
        lo=hi=v=None
        for x in y:                    # punto medio de los valores que aún servirían a todo el tramo
            if v is None or abs(x-v)>eps:
                b+=1
                if lo is not None and max(hi,x)-min(lo,x)<=2*eps: lo,hi=min(lo,x),max(hi,x); v=(lo+hi)/2
                else: lo=hi=v=x
            else: lo,hi=min(lo,x),max(hi,x)
        lo=hi=None
        for x in y:
            if lo is None or max(hi,x)-min(lo,x)>2*eps: c+=1; lo=hi=x
            else: lo,hi=min(lo,x),max(hi,x)
    log(que='curva',tipo=t,cada10min=5*N//60,al_cambiar=a,punto_medio=b,minimo=c)
log(que='tiempo',s=round(time.time()-t0,1))

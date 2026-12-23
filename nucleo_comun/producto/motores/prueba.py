"""Iluminacion: ordenes, lecturas y presencia. Sintetico. r = luz artificial necesaria (0..100), entero hacia arriba."""
import json, random, math, itertools, time
import numpy as np
t0=time.time(); N=3600; LAT=180
def dia(g):
    tipo=g.integers(3); pc,pn=[(1/2000,1/60),(1/60,1/60),(1/60,1/2000)][tipo]   # despejado, nubes y claros, cubierto
    pico=g.uniform(.8,2.2); t=np.arange(N); sol=pico*np.sin(np.pi*(t+200)/(N+400)); c=tipo==2; T=np.empty(N); s=.35 if c else 1.; ou=0.
    u=g.random(N); z=g.standard_normal(N); hond=g.uniform(.25,.6)
    for i in range(N):
        if u[i]<(pn if c else pc): c=not c; hond=g.uniform(.25,.6)
        s+=.25*((hond if c else 1.)-s); ou+=-.02*ou+(.012 if c else .003)*z[i]; T[i]=s*(1+ou)
    return np.clip(np.ceil(100*(1-sol*T)),0,100).astype(int).tolist(), int(tipo)
def rival(r,W,a):
    u=-9**9; n=ult=0; luz=0
    for i,x in enumerate(r):
        if not x<=u<=x+W: u=x+a; n+=1; ult=i
        elif i-ult>=LAT: n+=1; ult=i
        luz+=u
    return n,luz/len(r)
def memoria(r,W,f):
    lo,hi=1,0; u=-9**9; n=ult=0; luz=0      # ordenes que habrian valido desde el reinicio: [lo,hi]
    for i,x in enumerate(r):
        lo=max(lo,x); hi=min(hi,x+W)
        if not x<=u<=x+W:
            if lo>hi: lo,hi=x,x+W
            u=lo+int(f*(hi-lo)); n+=1; ult=i
        elif i-ult>=LAT: n+=1; ult=i
        luz+=u
    return n,luz/len(r)
def optimo(r,W):
    n=0; lo,hi=1,0
    for x in r:
        lo=max(lo,x); hi=min(hi,x+W)
        if lo>hi: n+=1; lo,hi=x,x+W
    return n
def lee(r,W,modo,p):
    """Orden centrada; se corrige solo al leer. Devuelve lecturas y fraccion fuera de franja."""
    u=None; sig=0; n=mal=0; vel=0; ant=None
    for i,x in enumerate(r):
        if i>=sig:
            n+=1
            if ant is not None: vel=.5*vel+.5*abs(x-ant[1])/(i-ant[0])
            ant=(i,x)
            if u is None or not x<=u<=x+W: u=x+W//2
            m=min(u-x,x+W-u)
            sig=i+(p if modo=='fijo' else int(min(p[1],max(1,p[0]*(m+1)/(vel+.02)))))
        mal+=not x<=u<=x+W
    return n,mal/len(r)
S={}
# P4a optimo voraz = programacion dinamica; P4b valor del juego = floor(log2(W+1))+1; P4c cota por camino
rng=random.Random(5); malos=0
for _ in range(3000):
    W=rng.randint(1,4); r=[rng.randint(0,8) for _ in range(rng.randint(1,9))]
    D={u:1 for u in range(13) if r[0]<=u<=r[0]+W}
    for x in r[1:]:
        m=min(D.values()); D={u:min(D.get(u,99),m+1) for u in range(13) if x<=u<=x+W}
    malos+= min(D.values())!=optimo(r,W)
    malos+= memoria(r,W,.5)[0]>(math.floor(math.log2(W+1))+1)*optimo(r,W)
f=[0]
for s in range(1,65): f.append(1+min(max(f[i],f[s-1-i]) for i in range(s)))
malos+=sum(f[s]!=math.floor(math.log2(s))+1 for s in range(1,65)); S['P4_desacuerdos']=malos
osc=[0,10]*200; S['oscilacion_W10']=dict(rival_centrado=rival(osc,10,5)[0],memoria=memoria(osc,10,.5)[0],optimo=optimo(osc,10)); print(S,flush=True)
A=[dia(np.random.default_rng([1,i])) for i in range(30)]; E=[dia(np.random.default_rng([2,i])) for i in range(30)]
def ic(a,b,k=2000):
    g=np.random.default_rng(0); i=g.integers(len(a),size=(k,len(a))); return [round(float(v),3) for v in [a.sum()/b.sum(),*np.quantile(a[i].sum(1)/b[i].sum(1),[.025,.975])]]
for W in (5,10,20):
    med=lambda F,p,X: np.array([F(r,W,p) for r,_ in X],float)
    pr=min(range(0,W+1),key=lambda a:med(rival,a,A)[:,0].sum()); pm=min([0,.25,.5,.75,1],key=lambda q:med(memoria,q,A)[:,0].sum())
    R,M=med(rival,pr,E),med(memoria,pm,E); o=np.array([optimo(r,W) for r,_ in E]); tip=np.array([t for _,t in E])
    d=dict(a_rival=pr,f_memoria=pm,rival=R[:,0].mean(),memoria=M[:,0].mean(),optimo_sin_latido=o.mean(),cociente=ic(M[:,0],R[:,0]),luz_rival=R[:,1].mean(),luz_memoria=M[:,1].mean(),luz_minima=float(np.mean([np.mean(r) for r,_ in E])),dias_peor=int((M[:,0]>R[:,0]).sum()),por_tipo={k:[int((tip==j).sum()),R[tip==j,0].mean(),M[tip==j,0].mean(),float(o[tip==j].mean())] for j,k in enumerate(['despejado','mixto','cubierto'])})
    S[f'P1_W{W}']=d; print(W,json.dumps(d),flush=True)
    # P2
    G=dict(fijo=[1,2,3,4,6,8,12,18,30,60],adapt=[(c,m) for c in (.05,.1,.2,.4,.8) for m in (6,30,90)]); q={}
    for modo,L in G.items():
        c=[(np.array([lee(r,W,modo,p) for r,_ in A]),p) for p in L]; ok=[(v[:,0].sum(),p) for v,p in c if v[:,1].mean()<=.02]
        q[modo]=(min(ok)[1] if ok else L[0])
    v={m:np.array([lee(r,W,m,q[m]) for r,_ in E]) for m in q}
    S[f'P2_W{W}']=d=dict(elegido=q,lecturas={m:v[m][:,0].mean() for m in v},fuera={m:v[m][:,1].mean() for m in v},cociente=ic(v['adapt'][:,0],v['fijo'][:,0])); print(json.dumps(d),flush=True)
    json.dump(S,open('resultados.json','w'),indent=1)
# P3 presencia: 60 dias; estancias y ausencias exponenciales, movimiento cada ~20 s, temporizador 10 min
g=random.Random(9); T=600; rep=ev=lat=0; ocu=0
for _ in range(60):
    mov=[]; t=g.expovariate(1/1800)
    while t<36000:
        fin=min(36000,t+g.expovariate(1/2400))
        while t<fin: mov.append(t); t+=g.expovariate(1/20)
        t=fin+g.expovariate(1/1800)
    u=-1e9
    for m in mov:
        if m-u>=60: rep+=1; u=m
    ini=None; cam=[0]
    for a,b in zip(mov,mov[1:]+[1e9]):
        if ini is None: ini=a; cam.append(a)
        if b-a>T: cam.append(a+T); ocu+=a+T-ini; ini=None
    ev+=len(cam)-1; cam.append(36000); lat+=sum(max(0,int((b-a)//1800)) for a,b in zip(cam,cam[1:]))
S['P3']=dict(repite60=rep/60,cambios=ev/60,latidos=lat/60,encendido=ocu/60/36000); S['segundos']=time.time()-t0
json.dump(S,open('resultados.json','w'),indent=1); print(S['P3'],S['segundos'])

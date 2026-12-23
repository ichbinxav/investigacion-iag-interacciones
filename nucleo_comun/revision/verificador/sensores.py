"""Sensores: bucle y oráculo propios. Uso: sensores.py serie…"""
import sys, os, csv, json, itertools, time, numpy as np
NC=os.path.abspath('../..'); AQ=os.getcwd(); sys.path[:0]=[NC,NC+'/integraciones/sensores']; import nucleo as N, ad_sensores as A
DAT=NC+'/../interacciones_recuperadas/XXXV'; res={r['data']:r for r in csv.DictReader(open(DAT+'/resultados.csv'))}
def datos(s):
    v=np.array([float(r[-1]) for r in list(csv.reader(open(f'{DAT}/datos/{s}.csv')))[1:]]); t=len(v)//3; u=np.sort(v[:t])[int(t*.95)]; return (v>u).astype(int),t,u
def corre(b,t,elige):
    """El adaptador solo recibe los bits ya deducidos por MI lógica; lo demás vale -999. Devuelve [(i,j,respuesta)]."""
    n=len(b); vis=np.full(n,-999); vis[:t]=b[:t]; log=[]
    def hay(i,j):
        i,j=int(i),int(j); assert t<=i<j<=n and j-i<=16; r=bool(b[i:j].max()); log.append((i,j,r)); return r
    ad=A.Sensores(b[:t].copy(),vis,hay); i=t; sab=np.full(n,-1); usados=0
    while i<n:
        e=ad.inicio(i); k=0
        while True:
            nd=N.Nodo(ad,e,k,float(k),False); a=elige(nd)
            if a is None: break
            e=ad.aplica(e,a); k+=1
        # deducción propia solo con las preguntas nuevas
        for a_,b_,r in log[usados:]:
            if not r: sab[a_:b_]=0
        for a_,b_,r in log[usados:]:
            if r:
                p=np.flatnonzero(sab[a_:b_]!=0)
                if len(p)==1: sab[a_+p[0]]=1
        usados=len(log); m=len(e[1]); assert (sab[i:i+m]>=0).all() and tuple(sab[i:i+m])==tuple(e[1]) and m>0; vis[i:i+m]=sab[i:i+m]; i+=m
    assert (sab[t:]==b[t:]).all(); return log
def first(x,p):
    y=[];c=0
    while len(y)<len(x):
        i=len(y);j=min(len(x),i+p[y[-1] if y else 0]);c+=1
        if not x[i:j].any(): y+=[0]*(j-i);continue
        while j-i>1:
            m=(i+j)//2;c+=1
            if x[i:m].any(): j=m
            else: y+=[0]*(m-i);i=m
        y.append(1)
    assert y==x.tolist(); return c
for s in sys.argv[1:]:
    t0=time.time(); b,t,u=datos(s); d=json.load(open(f'{NC}/integraciones/sensores/v1/politica_{s}.json')); pol=N.Politica(**d); r=res[s]
    lg=corre(b,t,pol.decide); mt=corre(b,t,lambda nd: 'mitad' if nd.acc else None)      # sin núcleo: siempre «mitad»
    # prueba de fuga: cambio al azar todos los bits desde una posición; las preguntas deben coincidir hasta la primera respuesta distinta
    fug=[]; rng=np.random.default_rng(5)
    for _ in range(2):
        c=int(rng.integers(t+1,len(b)-1)); b2=b.copy(); b2[c:]=rng.random(len(b)-c)<.3; l2=corre(b2,t,pol.decide); k=next((q for q,(x,y) in enumerate(zip(lg,l2)) if x!=y),min(len(lg),len(l2)))
        fug.append(dict(corte=c,comunes=k,misma_pregunta_en_la_primera_diferencia=k>=min(len(lg),len(l2)) or lg[k][:2]==l2[k][:2]))
    x=b[t:]; mini=sum(len(g) if a else -(-len(g)//16) for a,g in ((a,list(g)) for a,g in itertools.groupby(x.tolist())))
    o=dict(serie=s,n=len(x),nucleo=len(lg),siempre_mitad=len(mt),tipo=d['tipo'],mismas_preguntas=lg==mt,adaptive_mio=first(x,(int(r['after0']),int(r['after1']))),adaptive_csv=int(r['adaptive']),minimo_mio=mini,minimo_csv=int(r['lower']),split2_csv=int(r['split2']),dorfman_csv=int(r['dorfman']),umbral_ok=float(r['threshold'])==float(u),long_max=max(j-i for i,j,_ in lg),fuga=fug,seg=time.time()-t0)
    print(json.dumps(o,default=float),flush=True); open('sensores.jsonl','a').write(json.dumps(o,default=float)+'\n')

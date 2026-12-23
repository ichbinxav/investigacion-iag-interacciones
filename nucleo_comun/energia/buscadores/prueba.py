import ctypes as C, numpy as np, time, json, subprocess, os
from sklearn.datasets import load_sample_images
D=256; K=10; T0=time.time(); rng=np.random.default_rng(7)
L=C.CDLL('./busca.dylib'); f=lambda a:a.ctypes.data_as(C.c_void_p)
def uso():
    o=np.zeros(3); L.uso(f(o)); return o
def cod(X,s): return np.clip(np.rint(X/s),-127,127).astype(np.int8)
def datos(n):
    if n=='imagenes':
        B=[];A=[];E=[]
        for im in load_sample_images().images:
            g=im.mean(2)
            def tr(x0,x1,m):
                y=rng.integers(0,427-16,m); x=rng.integers(x0,x1-16,m)
                return np.stack([g[a:a+16,b:b+16].ravel() for a,b in zip(y,x)])
            B.append(tr(0,470,20000)); A.append(tr(470,550,50)); E.append(tr(550,640,100))
        return [np.concatenate(v).astype(np.float32) for v in (B,A,E)]
    m=40300
    if n=='espectro':   # 200 grupos, varianza ~ 1/j, girado al azar
        esc=np.arange(1,D+1)**-.5
        c=rng.normal(size=(200,D)); X=(c[rng.integers(0,200,m)]+rng.normal(size=(m,D)))*esc
        X=X@np.linalg.qr(rng.normal(size=(D,D)))[0]
    else: X=rng.normal(size=(m,D))
    X=X.astype(np.float32); return X[:40000],X[40000:40100],X[40100:]
def kmedias(X,c):
    M=X[rng.choice(len(X),c,False)].copy()
    for _ in range(6):
        a=np.argmax(X@M.T-.5*(M*M).sum(1),1)
        for j in range(c):
            w=a==j
            if w.any(): M[j]=X[w].mean(0)
    return M,np.argmax(X@M.T-.5*(M*M).sum(1),1)
res=[]
def guarda(): json.dump(res,open('resultados.json','w'),indent=1)
for nom in ['imagenes','espectro','isotropo']:
    B,A,E=datos(nom); n=len(B); mu=B.mean(0)
    M,a=kmedias(B,128); o=np.argsort(a,kind='stable'); B=np.ascontiguousarray(B[o]); ini=np.r_[0,np.cumsum(np.bincount(a,minlength=128))].astype(np.int32)
    u0=uso();t0=time.time()
    V=np.linalg.eigh(np.cov((B-mu).T.astype(np.float64)))[1][:,::-1]
    P=lambda Z:np.ascontiguousarray(((Z-mu).astype(np.float64)@V).astype(np.float32))
    X=P(B)
    def ficha(Z,dc,s):
        c=cod(Z[:,:dc],s); return np.ascontiguousarray(c),np.linalg.norm(Z[:,:dc].astype(np.float64)-c*np.float64(s),axis=1).astype(np.float32),np.linalg.norm(Z[:,dc:].astype(np.float64),axis=1).astype(np.float32)
    S=np.float32(np.quantile(np.abs(X[:,0]),.999)/127)
    F={32:ficha(X,32,S)}
    extra=(uso()-u0)[0]; textra=time.time()-t0
    for dc in(16,64): F[dc]=ficha(X,dc,S)
    So=np.float32(np.abs(B-mu).max()/127); CB=cod(B-mu,So); nx=(X*X).sum(1)
    def prep(Z):
        Y=P(Z); return dict(Z=np.ascontiguousarray(Z),Y=Y,F={d:ficha(Y,d,S) for d in F},C=cod(Z-mu,So),nq=len(Z),ord=np.argsort(-(Z@M.T-.5*(M*M).sum(1)),1).astype(np.int32))
    qa,qe=prep(A),prep(E)
    def corre(met,par,Q,np_):
        nq=Q['nq'];lis=np.ascontiguousarray(Q['ord'][:,:np_]);out=np.zeros((nq,K),dtype=[('d','f4'),('i','i4')]);l=C.c_double(0)
        fin=(nq,f(lis),np_,f(ini),K,f(out),C.byref(l)); fl=C.c_float
        u=uso();t=time.perf_counter()
        if met=='float32': L.plano(f(X),D,f(Q['Y']),*fin)
        elif met=='abandono': L.abandono(f(X),D,f(Q['Y']),*fin)
        elif met=='lotes': L.lotes(f(X),f(nx),n,D,f(Q['Y']),nq,K,f(out))
        elif met=='SQ8+repaso': L.repaso(f(X),D,f(Q['Y']),f(CB),D,fl(float(So)**2),None,f(Q['C']),None,par,*fin)
        elif met=='ficha+repaso':
            dc,R=par;c,e,r=F[dc];qc,_,qr=Q['F'][dc]; L.repaso(f(X),D,f(Q['Y']),f(c),dc,fl(float(S)**2),f(r),f(qc),f(qr),R,*fin)
        elif met=='CERT':
            c,e,r=F[par];qc,q_,qr=Q['F'][par]; L.cert(f(X),D,f(Q['Y']),f(c),par,fl(S),f(e),f(r),f(qc),f(q_),f(qr),n,*fin)
        t=time.perf_counter()-t; u=uso()-u
        return out['i'],t/nq,u/nq,l.value/nq
    ac=lambda a,b:float(np.mean([len(set(x)&set(y))/K for x,y in zip(a,b)]))
    va=corre('float32',None,qa,128)[0]; ve=corre('float32',None,qe,128)[0]
    np_=next(p for p in(1,2,4,8,16,32,64,128) if ac(corre('float32',None,qa,p)[0],va)>=.95)
    for esc,p in(('exacto',128),('IVF',np_)):
        ref=corre('float32',None,qa,p)[0]; best=lambda L_:min(L_,key=lambda z:z[0])[1]
        def minR(g):
            for R in(10,15,20,30,40,80,160,320,640):
                r=corre(*g(R),qa,p)
                if ac(r[0],ref)>=.99: return (min(corre(*g(R),qa,p)[1],r[1]),g(R))
        mets=[('float32',None),('abandono',None)]+([('lotes',None)] if esc=='exacto' else [])
        z=minR(lambda R:('SQ8+repaso',R)); mets+= [z[1]] if z else []
        z=[w for w in(minR(lambda R:('ficha+repaso',(dc,R))) for dc in F) if w]; mets+=[best(z)] if z else []
        mets.append(best([(min(corre('CERT',dc,qa,p)[1] for _ in range(2)),('CERT',dc)) for dc in F]))
        refe=corre('float32',None,qe,p)[0]; G={m[0]:[] for m in mets}
        for v in range(5):
            for m in (mets if v%2==0 else mets[::-1]): G[m[0]].append(corre(*m,qe,p))
        for m,par in mets:
            g=G[m]; res.append(dict(datos=nom,escenario=esc,nprobe=p,metodo=m,par=par,us=np.median([x[1] for x in g])*1e6,uJ=float(np.median([x[2][0] for x in g])*1e6),
              uJ_min=float(min(x[2][0] for x in g)*1e6),uJ_max=float(max(x[2][0] for x in g)*1e6),Minstr=float(np.median([x[2][1] for x in g])/1e6),enteros=g[0][3],recorridos=float(np.mean(np.diff(ini)[qe['ord'][:,:p]].sum(1))),
              acuerdo=ac(g[0][0],refe),consultas_distintas=int(sum(set(x)!=set(y) for x,y in zip(g[0][0],refe))),exhaustividad=ac(g[0][0],ve)))
            r=res[-1];print(f"{nom:9}{esc:7}{p:4} {m:13}{str(par):10}{r['us']:8.1f}us {r['uJ']:8.1f}uJ [{r['uJ_min']:.0f},{r['uJ_max']:.0f}] {r['Minstr']:.3f}Mi ent={r['enteros']:.0f}/{r['recorridos']:.0f} ac={r['acuerdo']:.4f} dist={r['consultas_distintas']} rec={r['exhaustividad']:.3f}",flush=True)
        guarda()
    # coste por consulta que no entra arriba: girar la consulta y hacer su ficha (lote de 200)
    u0=uso()[0]
    for _ in range(20): Y=P(E); ficha(Y,32,S)
    pr=(uso()[0]-u0)/20/len(E)*1e6
    ev=float(np.var(X[:,:32],0).sum()/np.var(X,0).sum())
    res.append(dict(datos=nom,metodo='_preparacion',J_construir=extra,s_construir=textra,uJ_consulta=pr,varianza32=ev)); guarda()
    print(nom,'construir PCA+ficha J',round(extra,2),'s',round(textra,2),'preparar consulta uJ',round(pr,2),'var32',round(ev,3),'t',round(time.time()-T0,1),flush=True)

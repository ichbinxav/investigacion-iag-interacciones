import numpy as np, json, time, zlib, itertools
t0=time.time(); n=100; M=10080
def guarda(k,v):
    open('resultados.jsonl','a').write(json.dumps({k:v})+'\n'); print(k,json.dumps(v),round(time.time()-t0,1),flush=True)
open('resultados.jsonl','w').close()
mu=np.random.default_rng(1).lognormal(0,1,n); mu*=n/mu.sum()
def nb(r,m,k=3.): return r.poisson(r.gamma(k,m/k))
def semana(sem,f=1.,simple=False):
    r=np.random.default_rng(sem); m=np.tile(mu,(M,1))*f
    if not simple:
        m*=(1+.5*np.sin(2*np.pi*np.arange(M)/1440))[:,None]
        for _ in range(20):
            a=r.integers(0,M-15); q=r.random(n)<r.uniform(.1,.6); m[a:a+15,q]*=r.uniform(5,20)
    return nb(r,m)
def optimos(logF,B):   # logF[i,s]; maximiza la suma con suma de margenes = b, para todo b<=B
    V=np.zeros(B+1); el=[]
    ix=np.arange(B+1)[:,None]-np.arange(B+1)[None]
    for i in range(len(logF)):
        W=np.where(ix>=0,V[np.maximum(ix,0)]+logF[i][None,:B+1],-np.inf); el.append(W.argmax(1)); V=W.max(1)
    def saca(b):
        s=[0]*len(logF)
        for i in range(len(logF)-1,-1,-1): s[i]=int(el[i][b]); b-=s[i]
        return np.array(s)
    return V,saca
def cdf(X,B):
    c=np.stack([np.bincount(np.minimum(x,B+1),minlength=B+2)[:B+1] for x in X.T]).cumsum(1)
    return np.log((c+1)/(len(X)+2))
def protocolo(X,s,T,para=True):
    o=X>s; val=o.sum(1); L=(X*o).sum(1); U=L+((~o)*s).sum(1); duda=~((L>T)|(U<=T))
    pol=np.zeros(len(X),int); dec=L>T
    if duda.any():
        q=np.argsort(-s,kind='stable'); Y=X[duda][:,q]; w=~o[duda][:,q]
        l=L[duda][:,None]+np.cumsum(Y*w,1); u=U[duda][:,None]+np.cumsum((Y-s[q])*w,1); k=np.cumsum(w,1)
        fin=(l>T)|(u<=T); j=fin.argmax(1); a=np.arange(len(j)); assert fin[a,j].all()
        pol[duda]=k[a,j] if para else k[:,-1]; dec[duda]=l[a,j]>T
    return val,pol,int((dec!=(X.sum(1)>T)).sum()),float(((val+pol)>0).mean())
fr=(np.arange(M)%1440)//360; C=400
def modelo(X):  # logaritmo de probabilidad por franja y servidor, suavizado con cola geometrica
    P=np.zeros((4,n,C+1)); cola=.5**np.minimum(np.arange(C+1)/4,60)
    cola/=cola.sum()
    for h in range(4):
        Z=np.minimum(X[fr==h],C)
        for i in range(n): P[h,i]=np.bincount(Z[:,i],minlength=C+1)
        P[h]=(P[h]+2*cola)/(len(Z)+2)
    return P
def bits(P,X,s=None):
    Z=np.minimum(X,C); p=P[fr[:,None],np.arange(n)[None],Z]
    if s is not None:
        F=P.cumsum(2); q=F[fr[:,None],np.arange(n)[None],np.minimum(s,C)[None]]; p=np.where(X<=s,q,p)
    return float(-np.log2(np.minimum(p,1)).sum()/len(X))
# comprobacion exhaustiva del teorema: 3 nodos, valores 0..3, T=0..8, todos los rectangulos
r=np.random.default_rng(5); ok=0; sub=[c for k in range(1,5) for c in itertools.combinations(range(4),k)]
for T in range(9):
    p=r.dirichlet(np.ones(4),3); best=0
    for R in itertools.product(sub,repeat=3):
        if sum(max(a) for a in R)<=T: best=max(best,np.prod([p[i][list(a)].sum() for i,a in enumerate(R)]))
    lf=np.full((3,T+1),0.); cc=np.log(np.minimum(p.cumsum(1),1))
    for i in range(3):
        for b in range(T+1): lf[i,b]=cc[i,min(b,3)]
    ok+=abs(np.exp(optimos(lf,T)[0][T])-best)<1e-12
guarda('teorema_exhaustivo',f'{ok}/9')
# suelo en caso independiente con distribucion conocida
from scipy.stats import nbinom
X=semana(77,simple=True)
for T in (130,160,200):
    F=nbinom.logcdf(np.arange(T+1)[None],3,(3/(3+mu))[:,None]); V,saca=optimos(F,T); s=saca(T)
    v,p,e,tr=protocolo(X,s,T); a=X.sum(1)>T
    guarda(f'suelo_T{T}',dict(suelo=1-float(np.exp(V[T])),medido=tr,et=float(np.sqrt(tr*(1-tr)/M)),alertas=float(a.mean()),mensajes=float((v+2*p).mean()),errores=e))
A,E,G=semana(11),semana(12),semana(13,1.5); P=modelo(A); sd=A.std(0); me=A.mean(0)
def otros(X):
    d=np.vstack([np.ones((1,n),bool),X[1:]!=X[:-1]])
    return dict(todo=n,cambio=float(d.sum(1).mean()),no_cero=float((X>0).sum(1).mean()))
BE={k:bits(P,X) for k,X in (('examen',E),('x1.5',G))}
for g in (1.3,2,4):
    T=int(g*150); V,saca=optimos(cdf(A,T),T); cand={'conocido':[],'conocido+parada':[],'nuestro':[]}
    for b in (.5,.65,.8,.9,1.):
        B=int(b*T); fam=[('nuestro',saca(B))]
        for w in [np.ones(n),me]+[me+z*sd for z in (.5,1,2,4)]:
            s=np.floor(w/w.sum()*B).astype(int); fam+=[('conocido',s),('conocido+parada',s)]
        for k,s in fam:
            v,p,_,_=protocolo(A,s,T,k!="conocido"); m=p.mean()
            if k!="conocido+parada": bi=bits(P,A,s)   # mismos margenes que el anterior
            cand[k].append((s,float((v+2*p).mean()),bi+15*m,bi+655*m))
    out={}
    for nom,X in (('examen',E),('x1.5',G)):
        res={'alertas':float((X.sum(1)>T).mean()),'A':otros(X),'B1':{'todo':BE[nom]},'B2':{'todo':BE[nom]}}; er=0
        for j,c in enumerate(('A','B1','B2'),1):
            for k in cand:
                s=min(cand[k],key=lambda z:z[j])[0]; v,p,e,tr=protocolo(X,s,T,k!='conocido'); er+=e
                res[c][k]=float((v+2*p).mean()) if j==1 else bits(P,X,s)+(15 if j==2 else 655)*float(p.mean())
            riv=min(v for k,v in res[c].items() if k!='nuestro'); res[c]['ahorro_vs_mejor']=1-res[c]['nuestro']/riv
            res[c]={k:round(v,4) for k,v in res[c].items()}
        res['errores']=er; out[nom]=res
        guarda(f'T{T}_{nom}',res)
# segunda prueba: crudo, histograma, contador
r=np.random.default_rng(9); a=np.log(1.0202); by=np.zeros(3); dec=tot=mal=0
for _ in range(300):
    x=np.maximum(1,(r.lognormal(r.normal(3,.3),.8,10000)*1000)).astype(np.int32)
    h=np.floor(np.log(x)/a).astype(int); c=np.bincount(h); z=np.flatnonzero(c)
    by+=[len(zlib.compress(x.astype('<i4').tobytes(),9)),len(zlib.compress(c[z[0]:].astype('<u2').tobytes(),9))+4,8]
    for t in np.quantile(x,.99)*r.uniform(.8,1.25,40):
        j=int(np.floor(np.log(t)/a)); alto=c[j+1:].sum(); m=c[j] if j<len(c) else 0
        v=(x>t).sum()>100; tot+=1
        if alto>100 or alto+m<=100: dec+=1; mal+=(alto>100)!=v
guarda('resumenes',dict(bytes_crudo_hist_contador=(by/300).round(1).tolist(),decididas=dec/tot,errores=int(mal)))

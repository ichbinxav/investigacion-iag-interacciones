"""Detector con certificado y rivales. Sin redes ni gradientes: conteos, busqueda y longitud de descripcion (nats)."""
import numpy as np, itertools as it, math
from numba import njit
from scipy.stats import chi2, binomtest
from leyes import *
LK=math.log(K); LN=math.log(NL)
SUB=[s for k in(1,2,3) for s in it.combinations(range(M),k)]
def cel(X,s):
    c=np.zeros(len(X),int)
    for i in s: c=c*K+X[:,i]
    return c
def llr(m,n):
    "logverosimilitud con m aciertos de n bajo ruido de reemplazo uniforme"
    q=min(max(m/n,1/K),1-1e-3); return m*math.log(q)+(n-m)*math.log((1-q)/(K-1)),q
# ---------- longitudes ESTRICTAS (parametros en rejilla fija, cumplen Kraft): base del certificado
QG=np.r_[np.arange(.25,.96,.05),.99]; FG=np.array([.01,.02,.04,.07,.1,.15,.25,.35,.5,.65,.8,.97]); RG=np.array([.1,.5,.9])
LCL=math.log(5)                                   # coste de decir la clase: tabla, puerta, mezcla, markov, ciclo
def estricta(m,n): return float(np.min(-(m*np.log(QG)+(n-m)*np.log((1-QG)/(K-1)))))+math.log(len(QG))
def cerca(g,p): p=min(max(p,1e-6),1-1e-6); return float(g[np.abs(np.log(g/(1-g))-math.log(p/(1-p))).argmin()])
def estricta_mk(d,M8,n):
    "redondea A y q a la rejilla y mide la verosimilitud real con esos valores"
    A=d['A']; S=len(A); Aq=np.zeros((S,S)); filas=1 if d['clase']=='mezcla' else S
    for s in range(S):
        z=0 if d['clase']=='mezcla' else s; o=[u for u in range(S) if u!=z]; f=cerca(FG,1-A[s,z]); Aq[s,z]=1-f
        if S==2: Aq[s,o[0]]=f
        else: r=cerca(RG,A[s,o[0]]/max(A[s,o].sum(),1e-12)); Aq[s,o[0]]=f*r; Aq[s,o[1]]=f*(1-r)
    q=float(QG[np.abs(QG-d['q']).argmin()]); ll=fb(M8[d['leyes']],Aq,q,K,np.zeros((S,n)),np.zeros((S,S)))
    return dict(d,Aq=Aq,qq=q,Lc=-ll+S*LN+filas*math.log(len(FG)*(1 if S==2 else len(RG)))+math.log(len(QG))+math.log(2)+LCL)
def nulo_catalogo(y,V):
    "menor -log verosimilitud posible con CUALQUIER ley del catalogo y CUALQUIER ruido iid sobre el residuo"
    n=len(y); H=np.stack([((y-V)%K==c).sum(1) for c in range(K)],1); e=-(H*np.log(np.maximum(H,1)/n)).sum(1); b=int(e.argmin())
    return float(e[b]),b*K+int(H[b].argmax())
# ---------- clases de modelo; cada una devuelve dict(clase,L,...) con L=longitud total
def m_catalogo(X,y,V):
    n=len(y); R=(y-V)%K; C=np.stack([(R==c).sum(1) for c in range(K)],1).ravel()
    l=int(C.argmax()); ll,q=llr(C[l],n)
    a=dict(clase='catalogo',ley=l,q=q,L=-ll+LN+.5*math.log(n)); b=dict(clase='catalogo',ley=None,q=1/K,L=n*LK)
    return min((a,b),key=lambda d:d['L']),a
def m_tabla(X,y):
    n=len(y); best=None
    for s in SUB:
        c=cel(X,s); nc=K**len(s); T=np.bincount(c*K+y,minlength=nc*K).reshape(nc,K)
        ll,q=llr(T.max(1).sum(),n); L=-ll+nc*LK+math.log(len(SUB))+.5*math.log(n)
        if best is None or L<best['L']: best=dict(clase='tabla',s=s,t=T.argmax(1),q=q,L=L,Lc=estricta(T.max(1).sum(),n)+nc*LK+math.log(len(SUB))+LCL)
    return best
@njit(cache=True)
def fb(E,A,q,K,G,Xi):
    "adelante-atras con S estados; E[s,t]=1 si la ley s acierta en t"
    S,n=E.shape; al=np.zeros((S,n)); c=np.zeros(n); e0=(1-q)/(K-1); ll=0.
    for t in range(n):
        z=0.
        for s in range(S):
            if t==0: p=1./S
            else:
                p=0.
                for u in range(S): p+=al[u,t-1]*A[u,s]
            al[s,t]=p*(q if E[s,t] else e0); z+=al[s,t]
        for s in range(S): al[s,t]/=z
        c[t]=z; ll+=np.log(z)
    be=np.ones(S); Xi[:]=0
    for t in range(n-1,-1,-1):
        for s in range(S): G[s,t]=al[s,t]*be[s]
        if t>0:
            w=np.empty(S)
            for s in range(S): w[s]=(q if E[s,t] else e0)*be[s]/c[t]
            nb=np.zeros(S)
            for u in range(S):
                for s in range(S):
                    x=A[u,s]*w[s]; nb[u]+=x; Xi[u,s]+=al[u,t-1]*x
            be=nb
    return ll
def em(L0,A0,M8,n,vueltas=25,iid=False):
    S=len(L0); L=list(L0); A=A0.copy(); q=.8; G=np.zeros((S,n)); Xi=np.zeros((S,S)); ant=-1e18
    for v in range(vueltas):
        ll=fb(M8[L],A,q,K,G,Xi)
        if ll-ant<1e-3: break
        ant=ll; res=(ll,list(L),A.copy(),q,G.copy())
        P=M8f_dot(M8,G)
        N=[int(P[:,s].argmax()) for s in range(S)]
        if len(set(N))==S: L=N
        q=min(max(sum(P[L[s],s] for s in range(S))/n,.21),1-1e-3)
        A=(Xi+.5)/(Xi+.5).sum(1,keepdims=True)
        if iid: A=np.tile((G.sum(1)+.5)/(G.sum(1)+.5).sum(),(S,1))
    return res
@njit(cache=True)
def M8f_dot(M8,G):
    P=np.zeros((M8.shape[0],G.shape[0]))
    for l in range(M8.shape[0]):
        for t in range(M8.shape[1]):
            if M8[l,t]:
                for s in range(G.shape[0]): P[l,s]+=G[s,t]
    return P
def inicios(R,M8,S):
    "R=(y-V)%K. Tres arranques deterministas"
    n=R.shape[1]; out=[]
    g=[];viv=np.ones(n,bool)
    for _ in range(S):
        c=M8[:,viv].sum(1).astype(int); c[g]=-1; l=int(c.argmax()); g.append(l); viv&=~M8[l].astype(bool)
        if viv.sum()<5: viv[:]=True
    out.append(g)
    H=np.stack([(R==c).sum(1) for c in range(K)],1); top=np.sort(H,1)[:,-S:].sum(1); b=int(top.argmax())
    out.append([b*K+int(c) for c in np.argsort(-H[b])[:S]])
    W=20; cnt={}
    for a in range(0,n-W+1,W//2):
        c=M8[:,a:a+W].sum(1).astype(int); l=int(c.argmax()); cnt[l]=cnt.get(l,0)+int(c[l])
    w=sorted(cnt,key=lambda l:-cnt[l])[:S]
    if len(w)==S: out.append(w)
    return out
def m_oculta(X,y,V):
    n=len(y); R=(y-V)%K; M8=np.zeros((NL,n),np.uint8)
    for c in range(K): M8[c::K]=(R==c)
    mejor=None; conj=set(); mez=None; cand=[]
    for S in(2,3):
        for g in inicios(R,M8,S):
            conj.add(tuple(sorted(g)))
            for st in(1/S,.85):
                A=np.full((S,S),(1-st)/(S-1)); np.fill_diagonal(A,st)
                ll,L,A,q,G=em(g,A,M8,n); conj.add(tuple(sorted(L)))
                Lt=-ll+S*LN+(S*(S-1)+1)*.5*math.log(n)+math.log(2)
                d=dict(clase='oculta',modo='markov',leyes=L,A=A,q=q,L=Lt,G=G.argmax(0)); cand.append(d)
                if mejor is None or Lt<mejor['L']: mejor=d
            ll,L,A,q,G=em(g,np.full((S,S),1/S),M8,n,iid=True); d=estricta_mk(dict(clase='mezcla',modo='iid',leyes=L,A=A,q=q,G=G.argmax(0)),M8,n)
            if mez is None or d['Lc']<mez['Lc']: mez=d
    ocs=min((estricta_mk(d,M8,n) for S in(2,3) for d in sorted([c for c in cand if len(c['leyes'])==S],key=lambda d:d['L'])[:2]),key=lambda d:d['Lc'])
    puerta=None
    for g in conj:
        S=len(g)
        for P in range(2,13):                                  # variable oculta ciclica
            f=np.arange(n)%P; L=list(g)
            for _ in range(3):
                C=np.stack([np.bincount(f,M8[l],minlength=P) for l in L]); a=C.argmax(0); h=a[f]
                L2=[int(M8[:,h==s].sum(1).argmax()) if (h==s).any() else L[s] for s in range(S)]
                if L2==L: break
                L=L2
            C=np.stack([np.bincount(f,M8[l],minlength=P) for l in L]); a=C.argmax(0)
            ll,q=llr(C.max(0).sum(),n); Lt=-ll+S*LN+P*math.log(S)+math.log(11*2)+.5*math.log(n)
            d=dict(clase='oculta',modo='ciclo',leyes=L,fase=a,q=q,L=Lt,G=a[f]); d['Lc']=estricta(C.max(0).sum(),n)+S*LN+P*math.log(S)+math.log(11*2)+LCL
            if Lt<mejor['L']: mejor=d
            if d['Lc']<ocs['Lc']: ocs=d
        for i in range(M):                                     # la "oculta" es funcion de algo visible
            f=X[:,i]; L=list(g)
            for _ in range(3):
                C=np.stack([np.bincount(f,M8[l],minlength=K) for l in L]); a=C.argmax(0); h=a[f]
                L2=[int(M8[:,h==s].sum(1).argmax()) if (h==s).any() else L[s] for s in range(S)]
                if L2==L: break
                L=L2
            C=np.stack([np.bincount(f,M8[l],minlength=K) for l in L]); a=C.argmax(0)
            ll,q=llr(C.max(0).sum(),n); Lt=-ll+S*LN+K*math.log(S)+math.log(M*2)+.5*math.log(n)
            if puerta is None or Lt<puerta['L']: puerta=dict(clase='puerta',leyes=L,i=i,a=a,q=q,L=Lt,Lc=estricta(C.max(0).sum(),n)+S*LN+K*math.log(S)+math.log(M*2)+LCL)
    return mejor,puerta,mez,ocs
# ---------- prediccion un paso adelante (se ven x_t y todos los y anteriores)
def predice(m,X,y,n):
    T=len(y); c=m['clase']
    if c=='catalogo': return pred(m['ley'],X)[n:] if m['ley'] is not None else np.zeros(T-n,int)
    if c=='tabla': return m['t'][cel(X,m['s'])][n:]
    F=np.stack([pred(l,X) for l in m['leyes']])
    if c=='puerta': return F[m['a'][X[:,m['i']]],np.arange(T)][n:]
    if m['modo']=='ciclo': return F[m['fase'][np.arange(T)%len(m['fase'])],np.arange(T)][n:]
    S=len(F); p=np.full(S,1/S); q=m['q']; out=np.zeros(T,int)
    for t in range(T):
        if t: p=p@m['A']
        w=np.zeros(K); np.add.at(w,F[:,t],p); out[t]=w.argmax()
        p=p*np.where(F[:,t]==y[t],q,(1-q)/(K-1)); p/=p.sum()
    return out[n:]
# ---------- pruebas de residuo por permutacion
@njit(cache=True)
def perm_obs(r,Cs,nc,K,B,seed):
    "max sobre subconjuntos del G estandarizado entre residuo y celda"
    np.random.seed(seed); n=len(r); Z=np.zeros((B+1,len(nc))); r=r.copy(); lg=np.zeros(n+1)
    for i in range(1,n+1): lg[i]=i*np.log(i)
    for b in range(B+1):
        if b: np.random.shuffle(r)
        for s in range(len(nc)):
            T=np.zeros(nc[s]*K,np.int64)
            for t in range(n): T[Cs[s,t]*K+r[t]]+=1
            Z[b,s]=lg[T].sum()
    return Z
@njit(cache=True)
def perm_mem(r,K,LM,B,seed):
    np.random.seed(seed); n=len(r); Z=np.zeros((B+1,2*LM)); r=r.copy()
    for b in range(B+1):
        if b: np.random.shuffle(r)
        for l in range(1,LM+1):
            T=np.zeros((K,K)); 
            for t in range(l,n): T[r[t-l],r[t]]+=1
            a=T.sum(1); c=T.sum(0); z=0.; d=0.
            for i in range(K):
                for j in range(K):
                    if a[i]*c[j]>0: z+=(T[i,j]-a[i]*c[j]/(n-l))**2/(a[i]*c[j]/(n-l))
                d+=T[i,i]
            Z[b,l-1]=z; Z[b,LM+l-1]=d
    return Z
def pmax(Z):
    s=Z.std(0)+1e-9; z=((Z-Z.mean(0))/s).max(1); return float((z>=z[0]-1e-12).mean())
S2=[s for s in SUB if len(s)<=2]
def p_obs(r,X,B,seed): return pmax(perm_obs(r,np.stack([cel(X,s) for s in S2]),np.array([K**len(s) for s in S2]),K,B,seed))
def p_mem(r,B,seed): return pmax(perm_mem(r,K,12,B,seed))
ALFA=.01; B=999
def residuo(m,X,y): return (y-predice(m,X,y,0))%K
def analiza(X,y,n,semilla=0):
    "devuelve {metodo: (estado, prediccion en reserva, extra)}; ajusta solo con los n primeros"
    Xe,ye=X[:n],y[:n]; V=todas(Xe); cat,cat1=m_catalogo(Xe,ye,V); tab=m_tabla(Xe,ye); ocu,pue,mez,ocs=m_oculta(Xe,ye,V)
    clases=[cat,tab,pue,ocu]; EST=dict(catalogo='catalogo',tabla='ley_observable',puerta='ley_observable',oculta='oculta',mezcla='mezcla_sin_memoria')
    out={}
    # 0 CERTIFICADO: alarma solo si una explicacion ajena comprime ln(1/ALFA) nats mas que lo mejor posible del catalogo
    e0,ln=nulo_catalogo(ye,V); ajenas=[tab,pue,mez,ocs]; m=min(ajenas,key=lambda d:d['Lc']); ev=e0-m['Lc']
    ses=dict(clase='catalogo',ley=ln,L=e0+LN+2*math.log(n)); amp=min([cat,ses],key=lambda d:d['L'])
    out['certificado']=(EST[m['clase']],predice(m,X,y,n),dict(ev=ev,m=m)) if ev>=math.log(1/ALFA) else ('catalogo',predice(amp,X,y,n),dict(ev=ev,m=amp))
    # 1 mismas clases ampliadas, elegidas solo por longitud (sin certificado)
    a=m if m['Lc']<amp['L'] else amp; out['mdl_ampliado']=(EST[a['clase']],predice(a,X,y,n),dict(m=a))
    # 1b residuos con permutacion (primera version de este trabajo; descartada como propuesta, queda como rival)
    r=residuo(cat,Xe,ye); p1=p_obs(r,Xe,B,semilla+1); p2=p_mem(r,B,semilla+2); alarma=min(p1,p2)<=ALFA/2
    if not alarma: est,m=EST['catalogo'],cat
    else:
        m=min(clases,key=lambda d:d['L'])
        if m['clase']=='oculta':
            vis=min([tab,pue],key=lambda d:d['L']); base=min([cat,vis],key=lambda d:d['L'])
            if p_mem(residuo(base,Xe,ye),B,semilla+3)>ALFA/2: m=base       # sin memoria no se afirma variable oculta
        est='sin_explicacion' if m['clase']=='catalogo' else EST[m['clase']]
    out['residuo_permutado']=(est,predice(m,X,y,n),dict(p_obs=p1,p_mem=p2,m=m))
    # 2 MDL/BIC completo: mismas hipotesis, sin pruebas
    m=min(clases,key=lambda d:d['L']); out['mdl_completo']=(EST[m['clase']],predice(m,X,y,n),dict(m=m))
    # 3 Bondad de ajuste clasica (chi2 asintotica) + MDL sobre lo visible
    r=residuo(cat,Xe,ye); ps=[]
    for s in S2:
        c=cel(Xe,s); T=np.bincount(c*K+r,minlength=K**len(s)*K).reshape(-1,K).astype(float); T=T[T.sum(1)>0]; T=T[:,T.sum(0)>0]
        if min(T.shape)<2: ps.append(1.); continue
        E=T.sum(1,keepdims=True)*T.sum(0)/T.sum(); ps.append(chi2.sf(((T-E)**2/E).sum(),(T.shape[0]-1)*(T.shape[1]-1)))
    al=min(ps)*len(ps)<=ALFA; m=min([cat,tab],key=lambda d:d['L']) if al else cat
    out['bondad_mdl']=('ley_observable' if al and m is tab else 'sin_explicacion' if al else 'catalogo',predice(m,X,y,n),{})
    # 4-5 arbol y arbol con pasado; 6 tabla completa. Alarma = gana al catalogo en validacion cruzada por bloques (McNemar, 1 %)
    from sklearn.tree import DecisionTreeClassifier as DT
    F1=np.concatenate([(X[:,:,None]==np.arange(K)).reshape(len(X),-1),X],1).astype(np.float32)
    R=(y-predice(cat1,X,y,0))%K; ret=[np.r_[np.full(l,-1),R[:-l]] for l in(1,2,3)]; yl=np.r_[-1,y[:-1]]
    F2=np.concatenate([F1,predice(cat1,X,y,0)[:,None],np.stack(ret+[yl],1),(np.stack(ret,1)[:,:,None]==np.arange(K)).reshape(len(X),-1)],1).astype(np.float32)
    blo=np.arange(n)*5//n
    def cv(F):
        best=None
        for h in(2,5,10,20,40):
            ok=np.zeros(n,bool)
            for b in range(5):
                a=blo!=b; ok[~a]=DT(min_samples_leaf=h,random_state=0).fit(F[:n][a],ye[a]).predict(F[:n][~a])==ye[~a]
            if best is None or ok.sum()>best[0].sum(): best=(ok,h)
        return best
    okc=np.zeros(n,bool)
    for b in range(5):
        a=blo!=b; mc,_=m_catalogo(Xe[a],ye[a],V[:,a]); okc[~a]=predice(mc,Xe[~a],ye[~a],0)==ye[~a]
    def gana(ok):
        u,d=(ok&~okc).sum(),(ok|okc).sum()-(ok&okc).sum(); return d>0 and binomtest(int(u),int(d),.5,alternative='greater').pvalue<=ALFA
    for nom,F in(('arbol',F1),('arbol_pasado',F2)):
        ok,h=cv(F); out[nom]=('alarma' if gana(ok) else 'catalogo',DT(min_samples_leaf=h,random_state=0).fit(F[:n],ye).predict(F[n:]),{})
    c=cel(X,range(M)); mod=np.bincount(ye,minlength=K).argmax()
    def tc(ci,yi,co):
        T=np.zeros((K**M,K),np.int32); np.add.at(T,(ci,yi),1); return np.where(T[co].sum(1)>0,T[co].argmax(1),mod)
    ok=np.zeros(n,bool)
    for b in range(5): a=blo!=b; ok[~a]=tc(c[:n][a],ye[a],c[:n][~a])==ye[~a]
    out['tabla_completa']=('alarma' if gana(ok) else 'catalogo',tc(c[:n],ye,c[n:]),{})
    out['solo_catalogo']=('catalogo',predice(cat,X,y,n),{})
    return out

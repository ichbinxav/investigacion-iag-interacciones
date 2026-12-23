import numpy as np, itertools, json, time, collections, sys
# ---------- cotas ajustadas de la aportación de un bloque a SUM(v), v>=0 entero ----------
def cotas(n,s,m,M,lo,hi,qa,qb):
    """lo,hi: (cols,bloques) min y max de cada clave; consulta qa<=k<=qb por columna. Devuelve L,U,estado (0 fuera,1 parcial,2 dentro)"""
    fuera=((hi<qa)|(lo>qb)).any(0); a=lo<qa; b=hi>qb
    sale=a|b; ambos=(a&b).any(0); r=np.where(ambos,2,1); ncol=sale.sum(0)
    dentro=~fuera&(ncol==0); parcial=~fuera&~dentro
    U=np.minimum(s-r*m,(n-r)*M); forz=(ncol==1)&~ambos
    L=np.where(forz,np.maximum(m,s-(n-1)*M),0)
    L=np.where(dentro,s,np.where(parcial,L,0)); U=np.where(dentro,s,np.where(parcial,U,0))
    return L,U,np.where(dentro,2,np.where(parcial,1,0))

def fuerza_bruta():
    # 1) cotas alcanzables: todas las tablas de 3 y 4 filas con claves 0..2 y valores 1..3
    filas=list(itertools.product((0,1,2),(0,1,2),(1,2,3))); malos=tot=0
    qs=[(a,b) for a in range(3) for b in range(a,3)]
    for nf in (3,4):
        R=np.array(list(itertools.combinations_with_replacement(range(27),nf))); F=np.array(filas)[R]
        k1,k2,v=F[...,0],F[...,1],F[...,2]
        meta=np.stack([v.sum(1),v.min(1),v.max(1),k1.min(1),k1.max(1),k2.min(1),k2.max(1)],1)
        um,inv=np.unique(meta,axis=0,return_inverse=True); inv=inv.ravel()
        for q1 in qs:
            for q2 in qs:
                c=(v*((k1>=q1[0])&(k1<=q1[1])&(k2>=q2[0])&(k2<=q2[1]))).sum(1)
                mn=np.full(len(um),99); mx=np.full(len(um),-1); np.minimum.at(mn,inv,c); np.maximum.at(mx,inv,c)
                L,U,_=cotas(nf,um[:,0],um[:,1],um[:,2],um[:,[3,5]].T,um[:,[4,6]].T,np.array([[q1[0]],[q2[0]]]),np.array([[q1[1]],[q2[1]]]))
                malos+=int(((L!=mn)|(U!=mx)).sum()); tot+=len(um)
    # 2) mínimo por ordenación = mínimo entre todos los subconjuntos
    rng=np.random.default_rng(5); mal2=0; N2=400
    for _ in range(N2):
        k=7; L=rng.integers(0,5,k); U=L+rng.integers(0,12,k); c=rng.integers(L,U+1); T=int(rng.integers(L.sum(),U.sum()+1))
        si=c.sum()>T; best=None
        for z in range(k+1):
            for R in itertools.combinations(range(k),z):
                R=list(R); q=np.ones(k,bool); q[R]=False
                if (c[R].sum()+L[q].sum()>T) if si else (c[R].sum()+U[q].sum()<=T): best=z;break
            if best is not None: break
        mal2+= best!=minimo(L,U,c,T)
    return dict(cotas_comprobadas=tot,cotas_mal=malos,minimos_comprobados=N2,minimos_mal=mal2)

def cuantos(g,D,estricto):
    """menor m tal que las m mayores ganancias suman > D (estricto) o >= D"""
    if (D<0 if estricto else D<=0): return 0
    c=np.cumsum(np.sort(g)[::-1]); return int(np.searchsorted(c,D,side='right' if estricto else 'left'))+1
def minimo(L,U,c,T):
    return cuantos(c-L,T-L.sum(),True) if c.sum()>T else cuantos(U-c,U.sum()-T,False)

def corre_orden(orden,L,U,c,T):
    """lee en un orden fijo hasta decidir"""
    lo=L.sum()+np.concatenate([[0],np.cumsum((c-L)[orden])]); hi=U.sum()-np.concatenate([[0],np.cumsum((U-c)[orden])])
    return int(np.argmax((lo>T)|(hi<=T))), 
def propio(L,U,c,e,T,modo):
    lo,hi,est=int(L.sum()),int(U.sum()),float(e.sum()); w=(U-L).astype(float)
    gy=e-L; gn=U-e
    if modo=='mix': gy=gy+.25*w; gn=gn+.25*w
    oy=np.argsort(-gy,kind='stable'); on=np.argsort(-gn,kind='stable'); vis=np.zeros(len(L),bool); iy=i_n=0; n=0
    while not(lo>T or hi<=T):
        if est>T:
            while vis[oy[iy]]: iy+=1
            b=oy[iy]
        else:
            while vis[on[i_n]]: i_n+=1
            b=on[i_n]
        vis[b]=True; n+=1; lo+=int(c[b]-L[b]); hi-=int(U[b]-c[b]); est+=c[b]-e[b]
    # cota inferior certificada SOLO con lo leído: ganancia real de lo leído, anchura de lo no leído
    if lo>T: lb=cuantos(np.where(vis,c-L,U-L),T-int(L.sum()),True)
    else: lb=cuantos(np.where(vis,U-c,U-L),int(U.sum())-T,False)
    return n,lb
def muestreo(L,U,c,e,T,rng,alfa=.01):
    N=len(L)
    if L.sum()>T or U.sum()<=T: return 0,bool(L.sum()>T)
    p=rng.permutation(N); z=(c-e)[p]; R=float((U-e).max()-(L-e).min()); k=7/3+3/2**.5
    lo=L.sum()+np.cumsum((c-L)[p]); hi=U.sum()-np.cumsum((U-c)[p]); det=(lo>T)|(hi<=T); nd=int(np.argmax(det))+1
    n,j=8,1
    while n<nd:
        lg=np.log(5/(alfa/(j*(j+1))/2)); x=z[:n]; rad=x.std()*(2*lg/n)**.5+k*R*lg/n; t=e.sum()+N*x.mean()
        if t-N*rad>T: return n,True
        if t+N*rad<=T: return n,False
        n=int(np.ceil(n*1.5)); j+=1
    return nd,bool(lo[nd-1]>T)

NF=2**20
def tabla(rng,ordn):
    x=np.arange(NF)/NF
    k1=x if ordn!='barajada' else rng.random(NF)
    if ordn=='buena': k1=x+.003*rng.standard_normal(NF)
    if ordn=='media': k1=x+.10*rng.standard_normal(NF)
    k2=rng.random(NF); fac=(1+.8*np.sin(9*k1))*(1+2*(k2>.8))
    v=np.maximum(1,(1000*fac*np.exp(.8*rng.standard_normal(NF)))).astype(np.int64); return np.stack([k1,k2]),v

def experimento(sem,nq,modos):
    out=[]; tcpu=collections.Counter()
    for oi,ordn in enumerate(('buena','media','barajada')):
        rng=np.random.default_rng([sem,oi]); K,v=tabla(rng,ordn)
        # cubo 64x64 por cuantiles de k1 y k2
        C=64; bor=[np.quantile(K[i],np.linspace(0,1,C+1)) for i in (0,1)]
        cel=[np.clip(np.searchsorted(bor[i],K[i],side='right')-1,0,C-1) for i in (0,1)]
        cubo=np.bincount(cel[0]*C+cel[1],v,C*C).reshape(C,C)
        cons=[]
        for _ in range(nq):
            w=rng.uniform(.05,.5); a=rng.uniform(0,1-w); q=[[a,a+w],[-1.,2.]]
            if rng.random()<.5: w2=rng.uniform(.2,.9); a2=rng.uniform(0,1-w2); q[1]=[a2,a2+w2]
            mg=10**rng.uniform(-3,0)*(1 if rng.random()<.5 else -1); cons.append((np.array(q),mg))
        for tb in (4096,256):
            nb=NF//tb; V=v.reshape(nb,tb); Kb=K.reshape(2,nb,tb); s=V.sum(1); m=V.min(1); M=V.max(1); lo=Kb.min(2); hi=Kb.max(2)
            for qi,(q,mg) in enumerate(cons):
                t0=time.perf_counter()
                sel=(K[0]>=q[0,0])&(K[0]<=q[0,1])&(K[1]>=q[1,0])&(K[1]<=q[1,1]); c=(v*sel).reshape(nb,tb).sum(1); tcpu['pasada']+=time.perf_counter()-t0
                S=int(c.sum()); T=int(S*(1+mg)); verdad=S>T
                t0=time.perf_counter(); L,U,es=cotas(tb,s,m,M,lo,hi,q[:,:1],q[:,1:])
                fr=np.prod(np.clip(np.minimum(hi,q[:,1:])-np.maximum(lo,q[:,:1]),0,None)/(hi-lo),0); e=np.clip(fr*s,L,U)
                p=es==1; base=int(s[es==2].sum()); Lp,Up,cp,ep=L[p],U[p],c[p],e[p]; Tp=T-base
                assert (Lp<=cp).all() and (cp<=Up).all()
                rE={md:propio(Lp,Up,cp,ep,Tp,md) for md in modos}; tcpu['propio']+=time.perf_counter()-t0
                np_=int(p.sum()); ms=minimo(Lp,Up,cp,Tp) if np_ else 0
                rC=corre_orden(np.arange(np_),Lp,Up,cp,Tp)[0]; rD=corre_orden(np.argsort(-(Up-Lp),kind='stable'),Lp,Up,cp,Tp)[0]
                den=[(bor[i][:-1]>=q[i,0])&(bor[i][1:]<=q[i,1]) for i in (0,1)]; toc=[(bor[i][1:]>=q[i,0])&(bor[i][:-1]<=q[i,1]) for i in (0,1)]
                cl=cubo[np.ix_(*den)].sum(); cu=cubo[np.ix_(*toc)].sum(); assert cl<=S<=cu; dec=bool(cl>T or cu<=T)
                rM,resM=muestreo(Lp,Up,cp,ep,Tp,rng)
                for md in modos: assert ms<=rE[md][0] and rE[md][1]<=ms
                n0,lb=rE[modos[0]]
                f=dict(sem=sem,orden=ordn,nb=nb,q=qi,margen=mg,A=int((es>0).sum()),B=np_,C=rC,D=rD,minimo=ms,cubo=dec,F=0 if dec else rD,M=rM,Mmal=int(resM!=verdad),lb=lb)
                for md in modos: f['E_'+md]=rE[md][0]
                out.append(f)
    return out,dict(tcpu)

def resumen(out,modo):
    cfg=collections.defaultdict(list)
    for f in out: f['E']=f['E_'+modo]; f['G']=0 if f['cubo'] else f['E']; cfg[(f['orden'],f['nb'])].append(f)
    ks=['A','B','C','D','E','minimo','lb','F','G','M']; tab={}
    for k,fs in cfg.items():
        tab[f'{k[0]}/{k[1]}']={x:round(100*float(np.mean([f[x] for f in fs]))/k[1],3) for x in ks}|dict(cubo_decide=round(float(np.mean([f['cubo'] for f in fs])),3),errM=sum(f['Mmal'] for f in fs),n=len(fs),peorE_D=round(max((f['E']-f['D']) for f in fs)/k[1],3),pierdeE_D=sum(f['E']>f['D'] for f in fs),probado_minimo=round(float(np.mean([f['lb']==f['E'] for f in fs])),3))
    tab['MEDIA']={x:round(float(np.mean([t[x] for t in tab.values()])),3) for x in ks}
    mar={}
    for a,b in ((.001,.01),(.01,.03),(.03,.1),(.1,.3),(.3,1)):
        for sg in (-1,1):
            fs=[f for f in out if a<=abs(f['margen'])<b and np.sign(f['margen'])==sg and f['B']>0]
            mar[f"{'SI' if sg<0 else 'NO'} {a}-{b}"]={x:round(float(np.sum([f[x] for f in fs])/np.sum([f['B'] for f in fs])),3) for x in ('C','D','E','minimo','lb','M')}|dict(cubo=round(float(np.mean([f['cubo'] for f in fs])),3),n=len(fs))
    return dict(tabla_pct_bloques=tab,por_margen_sobre_B=mar)
if __name__=='__main__':
    if sys.argv[1]=='ajuste':
        r=fuerza_bruta(); print(r); o,t=experimento(0,50,['gan','mix']); R={md:resumen(o,md) for md in ('gan','mix')}
        el=min(R,key=lambda m:R[m]['tabla_pct_bloques']['MEDIA']['E']); json.dump(dict(bruta=r,elegido=el,cpu=t,res=R),open('ajuste.json','w'),indent=1)
        print(el,t); [print(md,k,v) for md in R for k,v in R[md]['tabla_pct_bloques'].items()]
    else:
        el=json.load(open('ajuste.json'))['elegido']; O=[]; T=collections.Counter()
        for sem in (1,2,3):
            o,t=experimento(sem,60,[el]); O+=o; T.update(t); json.dump(O,open('examen_casos.json','w'))
        R=resumen(O,el); R['cpu']=dict(T); R['consultas']=len(O); json.dump(R,open('examen.json','w'),indent=1)
        for a in ('tabla_pct_bloques','por_margen_sobre_B'):
            for k,v in R[a].items(): print(k,v)
        print(R['cpu'],len(O))

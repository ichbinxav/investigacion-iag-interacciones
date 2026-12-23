import itertools, json, time
exec(open('prueba.py').read().split('sal={}')[0])
def cert_min(q,U,b,M):
    """Celdas minimas de las filas cambiadas U que certifican un vecino mas cercano; b = mejor distancia entre lo no cambiado (o None)."""
    te=(U-q)**2; du=te.sum(1); peor=np.maximum(q,M-q)**2; ac=np.cumsum(-np.sort(-te,1),1); mejor=1<<60
    def lb(t,A,dA):
        if len(A)==0 or t<=0: return 0
        return 1<<60 if (dA<t).any() else int((A<t).sum())+len(A)
    dm=min(int(du.min()),b if b is not None else 1<<60)
    if b is not None and b==dm: mejor=lb(b,ac,du)
    for w in np.flatnonzero(du==dm):
        ts=np.r_[peor.sum(),peor.sum()-np.cumsum(-np.sort(-(peor-te[w])))]; r=np.delete(ac,w,0); dr=np.delete(du,w)
        for k,t in enumerate(ts):
            if b is None or t<=b: mejor=min(mejor,k+lb(int(t),r,dr))
    return mejor
def bruta(q,U,b,M):
    n,d=U.shape; te=(U-q)**2; peor=np.maximum(q,M-q)**2; best=99
    for bits in itertools.product((0,1),repeat=n*d):
        s=np.array(bits).reshape(n,d); k=s.sum()
        if k>=best: continue
        lo=(te*s).sum(1); hi=(te*s+peor*(1-s)).sum(1)
        ok=b is not None and (lo>=b).all()
        for w in range(n): ok=ok or ((b is None or hi[w]<=b) and all(lo[j]>=hi[w] for j in range(n) if j!=w))
        if ok: best=k
    return best
g=np.random.default_rng(5); mal=0
for i in range(150):
    n,d=[(1,4),(2,3),(2,4),(3,2)][i%4]; q=g.integers(0,4,d); U=g.integers(0,4,(n,d)); b=None if i%5==0 and n>1 else int(g.integers(0,3*d))
    mal+=cert_min(q,U,b,3)!=bruta(q,U,b,3)
print('certificado minimo frente a fuerza bruta: 150 casos, discrepancias',mal,flush=True)
sal={'bruta_mal':int(mal),'min':[],'blas_inc':{}}
E_=datos(X,'examen')
for s in (0,1):
    cal=calendario(*E_,10,0,1000+s); T,QQ,ch,val,_,r=cal; T=T.astype(int).copy(); q=QQ[0].astype(int); tot=0; uni=[]
    for e in range(R):
        T[ch[e]]=val[e]; suc=np.zeros(N,bool); suc[ch[e]]=1; dk=((q[:,None]-T[~suc][None])**2).sum(2).min(1); U=T[ch[e]]
        tot+=sum(cert_min(q[i],U,int(dk[i]),16) for i in range(len(q)))
        c=np.cumsum((q[:,None]-U[None])**2,2); k=np.minimum((c<dk[:,None,None]).sum(2)+1,64); uni.append(k.max(0).mean()/64)
    p=corre(cal,1,4,4)[0]; sal['min'].append([tot,int(p[0])]); print('minimo',tot,'propuesta',p[0],'razon',p[0]/tot,'parte de celdas leidas por alguna consulta',np.mean(uni),flush=True)
# Suelo de tiempo del rival incremental con libreria de matrices: solo producto + minimo por consulta, sin mantener la lista
cal=calendario(*E_,10,0,1000); Q=cal[1][0].astype(np.float32); nq2=(Q*Q).sum(1)[:,None]
for r in (1,10,100,300,1000):
    v=[]
    for _ in range(200):
        U=cal[0][:r]; t=time.perf_counter(); F=U.astype(np.float32); d=nq2+(F*F).sum(1)-2*(Q@F.T); i=d.argmin(1); v.append(time.perf_counter()-t)
    sal['blas_inc'][r]=float(np.median(v)*1e6); print('matrices solo cambiadas r',r,'us',round(sal['blas_inc'][r],1),flush=True)
json.dump(sal,open('verifica.json','w'))

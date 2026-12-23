import numpy as np, ctypes as C, json, time, subprocess, sys
from sklearn.datasets import load_digits
subprocess.check_call(['cc','-O3','-mcpu=native','-shared','-fPIC','-o','nucleo_rec.dylib','nucleo_rec.c'])
lib=C.CDLL('./nucleo_rec.dylib'); lib.corre.restype=C.c_double
N,D,R=1000,64,20
P=lambda a:a.ctypes.data_as(C.c_void_p)
X=load_digits().data.astype(np.uint8); X=X[np.random.default_rng(1).permutation(len(X))]
Z=np.random.default_rng(2).integers(0,17,X.shape).astype(np.uint8)
def datos(X,quien):
    orden=np.argsort(-X[:N].astype(float).var(0))      # orden de pixeles: solo con la tabla inicial
    X=np.ascontiguousarray(X[:,orden]); T=X[:N]; res=X[N:1500]
    a=X[1500:1597]; e=X[1597:]
    return T,res,(a if quien=='ajuste' else e)
def calendario(T,res,Q,r,u,sem):
    g=np.random.default_rng(sem); fila=T.copy(); rs=res.copy(); nq=len(Q)
    ch=np.zeros((R,r),np.int32); val=np.zeros((R,r,D),np.uint8); nueva=np.zeros((R,nq),np.uint8); QQ=np.zeros((R+1,nq,D),np.uint8); QQ[0]=Q
    for e in range(R):
        ch[e]=g.choice(N,r,False); k=g.choice(len(rs),r,r>len(rs))
        val[e]=rs[k]; viejo=fila[ch[e]].copy(); fila[ch[e]]=val[e]
        if r<=len(rs): rs[k]=viejo
        QQ[e+1]=QQ[e]; s=g.random(nq)<u; nueva[e]=s
        # consulta nueva = otra del mismo grupo desplazada un pixel de brillo (distinta, misma naturaleza)
        if s.any():
            b=Q[g.integers(0,nq,s.sum())].astype(int)+g.integers(-1,2,(s.sum(),D)); QQ[e+1][s]=np.clip(b,0,16)
    return T,QQ,ch,val,nueva,r
def corre(cal,inc,m,B,aviso=1,cuenta=1):
    T,QQ,ch,val,nueva,r=cal; nq=QQ.shape[1]; c=np.zeros(3,np.int64); res=np.zeros((R,nq),np.int32)
    t=lib.corre(P(T),N,P(QQ),nq,R,r,P(ch),P(val),P(nueva),inc,m,B,aviso,cuenta,P(c),P(res)); return c,res,t
def tiempos(cal,cfgs,rep=7):
    v=[[] for _ in cfgs]
    for _ in range(rep):
        for i,k in enumerate(cfgs): v[i].append(corre(cal,*k,cuenta=0)[2])
    return [float(np.median(x)) for x in v]
def blas(cal,rep=5):
    T,QQ,ch,val,_,r=cal; T=T.astype(np.float32).copy(); tt=0; bien=[]
    for e in range(R):
        T[ch[e]]=val[e]; q=QQ[e+1].astype(np.float32); t=time.process_time()
        d=(T*T).sum(1)[None]-2*(q@T.T); i=d.argmin(1); tt+=time.process_time()-t
        bien.append(d[np.arange(len(q)),i]+(q*q).sum(1))
    return tt,np.array(bien).astype(np.int32)
def minimo(cal):
    """Terminos minimos de cualquier certificado, dando gratis todo lo que no ha cambiado (u=0)."""
    T,QQ,ch,val,_,r=cal; T=T.astype(np.int32).copy(); q=QQ[0].astype(np.int32); tot=0
    for e in range(R):
        T[ch[e]]=val[e]; suc=np.zeros(N,bool); suc[ch[e]]=1
        dk=((q[:,None]-T[~suc][None])**2).sum(2).min(1) if (~suc).any() else np.full(len(q),1<<30)
        U=T[ch[e]]; te=(q[:,None]-U[None])**2; du=te.sum(2)
        ac=np.cumsum(-np.sort(-te,2),2)                # cota inferior con los k mayores
        peor=np.maximum(q,16-q)[:,None]**2; ga=np.cumsum(-np.sort(-(peor-te),2),2); tp=peor.sum(2)[:,0]
        for i in range(len(q)):
            lb=lambda t,A: 0 if len(A)==0 else int((A<t).sum())+int((t>0)*len(A))   # min k con suma>=t
            w=int(du[i].argmin())
            if dk[i]<=du[i,w]: tot+=lb(dk[i],ac[i])
            else:
                resto=np.delete(ac[i],w,0); ts=np.r_[tp[i],tp[i]-ga[i,w]]; mejor=1<<60
                for k,t in enumerate(ts):
                    if t<=dk[i]: mejor=min(mejor,k+lb(t,resto))
                tot+=mejor
    return tot
sal={}
def guarda(): json.dump(sal,open('resultados.json','w'),indent=1)
t00=time.time()
for nom,XX in (('digitos',X),('azar',Z)):
    A=datos(XX,'ajuste'); E=datos(XX,'examen'); o={}; sal[nom]=o
    cal=calendario(*A,10,0,100)
    ms=(1,2,4,8,16); BS=(4,8,16,32)
    fam={'incremental':[(1,m,64) for m in ms],'propuesta':[(1,m,B) for m in ms for B in BS],'rehacer_parada':[(0,1,B) for B in BS]}
    aj={}
    for f,l in fam.items():
        n=[int(corre(cal,*k)[0][:2].sum()) for k in l]; t=tiempos(cal,l,5)
        aj[f]={'calculos':l[int(np.argmin(n))],'tiempo':l[int(np.argmin(t))]}
    o['ajuste']=aj; print(nom,aj,flush=True); guarda(); o['examen']=[]
    for u in (0,.1):
        for r in (1,10,100,300,1000) if nom=='digitos' else (10,):
            for s in range(5) if r==10 else range(2):
                cal=calendario(*E,r,u,1000+s); ref,rr,_=corre(cal,0,1,64)
                f={'r':r,'u':u,'sem':s,'rehacer':ref.tolist()}
                bt,br=blas(cal); f['t_blas']=bt; mal=int((br!=rr).sum())
                for k in fam:
                    c,x,_=corre(cal,*aj[k]['calculos']); mal+=int((x!=rr).sum()); f[k]=c.tolist()
                    if k!='rehacer_parada': c2,x,_=corre(cal,*aj[k]['calculos'],aviso=0); mal+=int((x!=rr).sum()); f[k+'_sin_aviso']=c2.tolist()
                L=[(0,1,64)]+[aj[k]['tiempo'] for k in fam]+[aj['incremental']['tiempo']+(0,),aj['propuesta']['tiempo']+(0,)]
                f['t']=dict(zip(['rehacer']+list(fam)+['incremental_sin_aviso','propuesta_sin_aviso'],tiempos(cal,L)))
                f['distintas']=mal
                if u==0 and r==10 and s<2: f['minimo_terminos']=int(minimo(cal))
                o['examen'].append(f); guarda()
            g=[x for x in o['examen'] if x['r']==r and x['u']==u]
            q=lambda k:np.mean([sum(x[k][:2]) for x in g])/np.mean([sum(x['rehacer'][:2]) for x in g])
            print(nom,'u',u,'r',r,'calc/rehacer',{k:round(q(k),4) for k in ('incremental','propuesta','rehacer_parada','incremental_sin_aviso','propuesta_sin_aviso')},
              'prop/inc',[round(sum(x['propuesta'][:2])/sum(x['incremental'][:2]),3) for x in g],'t us/ronda',{k:round(1e6/R*np.mean([x['t'][k] for x in g]),1) for k in g[0]['t']},'blas',round(1e6/R*np.mean([x['t_blas'] for x in g]),1),
              't prop/inc',[round(x['t']['propuesta']/x['t']['incremental'],3) for x in g],'mal',sum(x['distintas'] for x in g),'min',[(x['minimo_terminos'],x['propuesta'][0],x['incremental'][0]) for x in g if 'minimo_terminos' in x],flush=True)
print('segundos',time.time()-t00)

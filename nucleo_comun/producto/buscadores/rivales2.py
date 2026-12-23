# rivales SIN certificado: codigo corto -> R candidatos en int8 entero (base PCA) -> F en float32. l, R y F, solo con ajuste.
import sys,json; from prueba import *
for nom in sys.argv[1:]:
    X,QA,QE,QC=datos(nom); n,d=X.shape; V=np.linalg.svd(np.cov(X.T))[0]; mu=X.mean(0)
    Xp=(X-mu)@V; lo=Xp.min(0);st=np.maximum((Xp.max(0)-lo)/255,1e-12);Xq=lo+st*np.round((Xp-lo)/st); en=lambda l:(Xp[:,l:]**2).sum(1)[None]
    CQ=(QA,QE,QC); Qs=[(Q-mu)@V for Q in CQ]; Dv=[d2(Q,X) for Q in CQ]; dk=[np.partition(D,K-1,1)[:,K-1:K]*(1+1e-12) for D in Dv]; Dq=[d2(Q,Xq) for Q in Qs]
    def rec(orden,i,R,F):                                 # un vecino verdadero se recupera si pasa los dos filtros
        c=orden[i][:,:R]; m=F or K; e=np.take_along_axis(Dq[i],c,1)
        if R>m: c=np.take_along_axis(c,np.argpartition(e,m-1,1)[:,:m],1)
        return np.minimum((np.take_along_axis(Dv[i],c,1)<=dk[i]).sum(1)/K,1)
    out={}
    for et in ['pca4','pca8','pca12','pca16','pca24','pca32','1bit']:
        if et=='1bit': base,extra,cods=d/8+8,d,[unbit(X,Q)[0] for Q in CQ]
        else: l=int(et[3:]); base,extra,cods=l+4,d-l,[d2(Q[:,:l],Xq[:,:l])+en(l) for Q in Qs]
        orden=[np.argsort(c,1)[:,:1200] for c in cods]; mejor=None
        for F in (0,12,15,20):
            for R in (10,13,16,20,25,30,37,45,55,65,80,100,120,150,200,250,300,400,500,700,1000):
                if R<F: continue
                b=n*base+R*extra+F*4*d
                if mejor and b>=mejor[0]: break
                if rec(orden,0,R,F).mean()>=.99: mejor=(b,R,F); break
        if mejor:
            b,R,F=mejor; e,c=rec(orden,1,R,F),rec(orden,2,R,F)
            out[et]=dict(R=R,F=F,bytes=b,recall=e.mean(),consultas_con_fallo=(e<1).mean(),recall_cambio=c.mean())
    print(nom,json.dumps(out,default=float),flush=True); json.dump(out,open(f'riv_{nom}.json','w'),indent=1,default=float)

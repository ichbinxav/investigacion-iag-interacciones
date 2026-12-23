import json, numpy as np, warnings
warnings.filterwarnings("ignore")
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
X,y=load_digits(return_X_y=True); X=np.minimum(X,15).astype(int)
g=np.random.default_rng(0); o=g.permutation(len(X)); X,y=X[o],y[o]
a,b,c=np.split(np.arange(len(X)),[600,1200]); BP=np.array([8,4,2,1])
def lee(x,w,t,orden,sabe=None,grupo=1):
    """orden: lista (pixel, plano). Para cuando [lo,hi] no cruza t. sabe: bits ya conocidos por pixel."""
    k=np.zeros(64,int) if sabe is None else sabe
    val=np.array([(x[i]>>(4-k[i]))<<(4-k[i]) for i in range(64)]); res=(1<<(4-k))-1
    lo=(w*val+np.minimum(0,w*res)).sum(); hi=(w*val+np.maximum(0,w*res)).sum(); n=0
    for i,p in orden:
        if lo>t or hi<=t: break
        if k[i]>p: continue
        bit=(x[i]>>(3-p))&1; d=w[i]*BP[p]
        # antes el bit podia valer 0 o 1
        lo+=d*bit-min(0,d); hi+=d*bit-max(0,d); k[i]=p+1; n+=1
    else:
        s=float((w*x).sum()); lo=hi=s
    return bool((lo+hi)/2>t), n, k
out=[]
for cl in range(10):
    m=LogisticRegression(C=.01,max_iter=2000).fit(X[a],y[a]==cl); w=m.coef_[0]; t=-m.intercept_[0]
    ip=np.argsort(-abs(w)); oL=[(i,p) for i in ip for p in range(4)]; oP=[(i,p) for p in range(4) for i in ip]
    oPL=sorted(oL,key=lambda q:-abs(w[q[0]])*BP[q[1]])
    ver=(X[c]@w)>t; r={"clase":cl,"n":len(c),"positivos":int(ver.sum()),"err":0}
    tot={"P":0,"L":0,"PL":0}; pix=[];suelo=[]
    for x,v in zip(X[c],ver):
        for nm,od in (("P",oP),("L",oL),("PL",oPL)):
            s,n,k=lee(x,w,t,od)
            if nm=="L": n=4*int((k>0).sum())
            tot[nm]+=n; r["err"]+=s!=v
            if nm=="PL": pix.append((k>0).sum())
        # suelo: bits sueltos que mas acercan a la respuesta, sin exigir orden dentro del pixel
        B=((x[:,None]>>np.array([3,2,1,0]))&1)*w[:,None]*BP; W=w[:,None]*BP
        if v: base=np.minimum(0,W).sum(); gan=(B-np.minimum(0,W)).ravel(); falta=t-base
        else: base=np.maximum(0,W).sum(); gan=(np.maximum(0,W)-B).ravel(); falta=base-t
        cs=np.cumsum(np.sort(gan)[::-1])
        suelo.append(0 if (falta<0 if v else falta<=0) else 1+int((cs<=falta+1e-9).sum() if v else (cs<falta-1e-9).sum()))
    N=len(c); r.update({q:tot[q]/N/256 for q in tot}); r["pix_PL"]=float(np.mean(pix)); r["suelo"]=float(np.mean(suelo))/256
    # rival fijo: m pixeles, b bits; el resto se rellena con la media de ajuste-entrenamiento
    mejor=None; va=(X[b]@w)>t; mu=X[a].mean(0)
    def fijo(Z,mm,bb):
        q=4-bb; V=np.tile(mu,(len(Z),1)); s=ip[:mm]; V[:,s]=((Z[:,s]>>q)<<q)+((1<<q)-1)/2; return (V@w)>t
    for bb in (1,2,3,4):
        for mm in range(1,65):
            if mm*bb<(mejor[0] if mejor else 999) and (fijo(X[b],mm,bb)!=va).mean()<=.01: mejor=(mm*bb,mm,bb)
    r["rival"]=mejor[0]/256; r["rival_mb"]=mejor[1:]; r["rival_err"]=float((fijo(X[c],*mejor[1:])!=ver).mean())
    # secuencias
    T=R=RPL=PL2=0
    for x0 in X[c][:150]:
        x=x0.copy(); k=None
        for f in range(8):
            av=0
            if f:
                ch=g.choice(64,3,replace=False); x=x.copy(); x[ch]=X[g.choice(a),ch]; av=3*6; k=k.copy(); k[ch]=0
            T+=256; R+=256 if f==0 else 12+av
            s,n,k=lee(x,w,t,oPL,k); RPL+=n+av; v=(x@w)>t; r["err"]+=s!=v
            s,n,_=lee(x,w,t,oPL); PL2+=n; r["err"]+=s!=v
    r.update(R=R/T,RPL=RPL/T,PLsec=PL2/T); out.append(r); print(json.dumps(r,default=int),flush=True)
    json.dump(out,open("resultados.json","w"),default=int,indent=0)
f=lambda q:np.mean([r[q] for r in out])
print({q:round(f(q),4) for q in ("P","L","PL","suelo","rival","rival_err","pix_PL","R","PLsec","RPL","err")})
print("PxL",[round(r["PL"]/(r["P"]*r["L"]),2) for r in out]); print("RxPL",[round(r["RPL"]/(r["R"]*r["PLsec"]),2) for r in out])

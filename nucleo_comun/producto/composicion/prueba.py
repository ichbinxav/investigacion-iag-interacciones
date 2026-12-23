import json, itertools as it, random, math
import numpy as np
out={}
def guarda(k,v):
    out[k]=v; json.dump(out,open('resultados.json','w'),indent=1,ensure_ascii=False,default=float); print(k,v,flush=True)
rng=np.random.default_rng(0); random.seed(0)
subs=lambda m:[S for k in range(m+1) for S in it.combinations(range(m),k)]
# --- teoremas en casos pequeños
viol=dict(cotas=0,submod=0,emparedado=0,orden2=0,bloques=0,afin=0); e=1e-9
for t in range(2000):
    m=int(rng.integers(2,5)); n=8; w=rng.dirichlet(np.ones(n))
    r=rng.random((m,n)) if t%2 else (rng.random((m,n))<.6)*1.
    s={S:1-float((w*np.prod(r[list(S)],axis=0)).sum()) if S else 0. for S in subs(m)}
    N=tuple(range(m)); iso=[s[(i,)] for i in N]; dj=[s[N]-s[tuple(x for x in N if x!=i)] for i in N]
    for S in subs(m):
        if S: viol['cotas']+= not(max(iso[i] for i in S)-e<=s[S]<=min(1,sum(iso[i] for i in S))+e)
        fu=[i for i in N if i not in S]
        lo=max(sum(dj[i] for i in S), s[N]-sum(iso[i] for i in fu)); hi=s[N]-sum(dj[i] for i in fu)
        viol['emparedado']+= not(lo-e<=s[S]<=hi+e)
        for i,j in it.permutations(fu,2):
            a=lambda *x:s[tuple(sorted(S+x))]
            viol['submod']+= a(i)-s[S] < a(i,j)-a(j)-e
    d=rng.random(2); c12=d[0]+d[1]*(1-iso[0]); c21=d[1]+d[0]*(1-iso[1])
    viol['orden2']+= (c12<c21-e)!=(d[0]*iso[1]<d[1]*iso[0]-e) and abs(c12-c21)>1e-7
    # bloques de 2 átomos, gasto fijo proporcional al trabajo del bloque
    phi=rng.random(); R=np.prod(r,axis=0); b=w.reshape(4,2).sum(1); on=(R.reshape(4,2)>0).any(1)
    tot=1-((1-phi)*(w*R).sum()+phi*(b*on).sum()); viol['bloques']+= not((1-phi)*s[N]-e<=tot<=s[N]+e)
    L=rng.random(4)*2; er=rng.random(4)
    f=lambda o:__import__('functools').reduce(lambda x,i:L[i]*x+er[i],o,0.)
    o=sorted([i for i in range(4) if L[i]>1],key=lambda i:er[i]/(L[i]-1))+sorted([i for i in range(4) if L[i]<=1],key=lambda i:-er[i]/(1-L[i]+1e-300))
    viol['afin']+= f(o)>min(map(f,it.permutations(range(4))))+e
guarda('violaciones',viol)
# --- ahorros exactos: ¿un único certificado mínimo? todas las funciones de 3 bits
X=list(it.product((0,1),repeat=3)); unico=comp=0; tot=0; desac=0
for F in range(256):
    f={x:F>>i&1 for i,x in enumerate(X)}
    for x in X:
        suf={C for C in subs(3) if all(f[y]==f[x] for y in X if all(y[i]==x[i] for i in C))}
        mini=[C for C in suf if not any(set(D)<set(C) for D in suf)]
        cerr=all(tuple(sorted(set(A)&set(B))) in suf for A in suf for B in suf)
        tot+=1; unico+=len(mini)==1; desac+=cerr!=(len(mini)==1)
guarda('certificado_unico',dict(pares=tot,unico=unico,desacuerdos_con_T7=desac))
# --- orden con tres: marginales iguales, orden distinto
w=np.full(20,.05); A=np.arange(20)<10; B=np.arange(20)<9; C=(np.arange(20)>=10)&(np.arange(20)<18)
def coste(o):
    U=np.ones(20,bool); c=0
    for M in o: c+=w[U].sum(); U&=~M
    return round(c,3)
guarda('orden3',{'por_aislados_ABC':coste([A,B,C]),'mejor':min(coste(o) for o in it.permutations([A,B,C])),'ACB':coste([A,C,B])})
# --- datos reales
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
X,y=load_digits(return_X_y=True); p=np.random.default_rng(1).permutation(len(X)); X=X[p];y=y[p]
Xa,ya,Xe,ye=X[:897],y[:897],X[897:],y[897:]
cl=LogisticRegression(penalty='l1',solver='liblinear',C=.02) 
from sklearn.multiclass import OneVsRestClassifier
cl=OneVsRestClassifier(cl).fit(Xa,ya); W=np.vstack([q.coef_ for q in cl.estimators_]); b0=np.array([q.intercept_[0] for q in cl.estimators_])
ref=(Xe@W.T+b0).argmax(1); guarda('acierto_ref',float((ref==ye).mean()))
orden=np.argsort(-np.abs(W).max(0),kind='stable')
V=Xa.std(0)<1.0; Z=(W==0).all(0); Fi=(np.arange(64)//8)%2==1
def para(vivos):
    """lee en orden fijo solo píxeles vivos; los demás se toman como 0; para cuando la clase ganadora ya es segura"""
    o=[i for i in orden if vivos[i]]; n=len(Xe); leidos=np.full(n,len(o)); z=np.tile(b0,(n,1)); hecho=np.zeros(n,bool)
    D=W[:,None,:]-W[None,:,:]                         # g-k
    resto=16*np.minimum(D[:,:,o],0)                   # peor caso para la diferencia
    suf=np.concatenate([np.cumsum(resto[:,:,::-1],2)[:,:,::-1],np.zeros((10,10,1))],2)
    for k in range(len(o)+1):
        g=z.argmax(1); m=z[np.arange(n),g][:,None]-z+suf[g,:,k]; m[np.arange(n),g]=1
        ok=(m>0).all(1)&~hecho; leidos[ok]=k; hecho|=ok
        if k<len(o): z=z+Xe[:,[o[k]]]*W[:,o[k]]
    m=np.zeros((n,64),bool)
    for k,i in enumerate(o): m[:,i]=k<leidos
    return m,(Xe*vivos@W.T+b0).argmax(1)
n=len(Xe); leeP,_=para(np.ones(64,bool))
R=[np.tile(~V,(n,1)),np.tile(~Z,(n,1)),leeP,np.tile(~Fi,(n,1))]; nom='VZPF'
verdad=[];real=[];filas=[]; caso=[]
for S in subs(4):
    M=np.ones((n,64),bool)
    for i in S: M&=R[i]
    por=1-M.mean(1); caso.append(por); verdad.append(por.mean())
    viv=np.ones(64,bool)
    for i,Q in ((0,V),(1,Z),(3,Fi)):
        if i in S: viv&=~Q
    if 2 in S: m,resp=para(viv); rs=1-m.mean()
    else: resp=(Xe*viv@W.T+b0).argmax(1); rs=1-viv.mean()
    real.append(rs); filas.append([S,rs,float((resp==ref).mean())])
verdad=np.array(verdad); real=np.array(real); caso=np.array(caso); iso=verdad[1:5]
suma=np.array([min(1,sum(iso[i] for i in S)) for S in subs(4)]); prod=np.array([1-np.prod([1-iso[i] for i in S]) for S in subs(4)])
guarda('tabla',[dict(ahorros=''.join(nom[i] for i in S) or '-',real=round(float(r),4),registro=round(float(v),4),suma=round(float(a),4),producto=round(float(q),4),igual_respuesta=round(ig,4)) for (S,_,ig),r,v,a,q in zip(filas,real,verdad,suma,prod)])
g=np.random.default_rng(2); err=[]; errR=[]
for _ in range(200):
    q=caso[:,g.integers(0,n,323)].mean(1); err.append(abs(q-verdad).max()); errR.append(abs(q-real).max())
err=np.array(err)
guarda('error_max',dict(registro_vs_real=float(abs(verdad-real).max()),suma=float(abs(suma-real).max()),producto=float(abs(prod-real).max()),muestra323_dentro_010=float((err<=.1).mean()),muestra323_peor=float(err.max()),muestra323_vs_real_peor=float(max(errR))))
# coste de averiguarlo, en lecturas por imagen de muestra
nz=[1-r for r in real]
guarda('coste_medir',dict(registro_unico=64,ejecutar_16=float(64*sum(nz))))

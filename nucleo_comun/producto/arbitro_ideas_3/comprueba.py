import json,math,itertools,numpy as np,warnings,time
from math import comb
t0=time.time(); R={}
def g_(k,v): R[k]=v; json.dump(R,open('comprueba.json','w'),indent=1,ensure_ascii=False,default=float); print(k,v,flush=True)
# 1 mayoria
o={}
for n in (3,5,9,101):
    m=n//2; p=comb(n-1,m)/2**(n-1)
    D=sum(t*2*comb(t-1,m)/2**t for t in range(m+1,n+1))
    o[n]=dict(techo=1-p,ahorro_optimo=1-D/n)
g_('1_mayoria',o)
# 3a ventanas 1D, todo unos: minimo de celdas
o=[]
for N,w in ((4,3),(6,5),(7,5),(8,5),(13,7)):
    k=(w+1)//2
    b=next(s for s in range(N+1) if any(all(sum(i in c for i in range(j,j+w))>=k for j in range(N-w+1)) for c in map(set,itertools.combinations(range(N),s))))
    o.append(dict(N=N,w=w,k=k,minimo=b,fraccion=b/N))
g_('3a_mayoria_bordes',o)
o=[]
for w,k,H in ((2,1,4),(3,2,6),(5,3,10)):
    le=[]
    for l in range(H):  # ventanas = w niveles seguidos; todo unos
        if any(sum(x in le for x in range(j,j+w))<k for j in range(max(0,l-w+1),min(l,H-w)+1)): le.append(l)
    opt=sum(2**l for l in range(H) if l%w<k); o.append(dict(w=w,k=k,H=H,niveles=le,arriba_abajo=sum(2**l for l in le),minimo=opt,N=2**H-1))
g_('3b_arbol',o)
# 4 proceso entero
g=np.random.default_rng(5); o=[]; H=3000; m=10; f=1-.05**(1/(m+1))
pats={'todo':np.ones(H,bool),'mitad':np.arange(H)>=H//2,'ultimos_11':np.arange(H)>=H-11,'cada_37':np.arange(H)%37==0}
for nom,x in pats.items():
    A=g.random((2000,H))<f; det=A&x; par=np.where(det.any(1),det.argmax(1),H)
    sv=((x&~A)&(np.arange(H)[None]<par[:,None])).sum(1); o.append((nom,float((sv>m).mean())))
g_('4_promesa',o)
f=1-.05**(1/101); o=[]
for e in (1e-3,1e-4):
    for H in (1e5,1e6,1e7):
        r=f*e; o.append(dict(fallo=e,H=H,vigilancia=f,fraccion_de_usos_con_regla=(1-(1-r)**H)/(r*H)))
g_('4b_vida_m100',o)
# 5
B=json.load(open('../aprender_coste/resultado.json'))['B']; o=[]
for r in B:
    if r['regla']=='optima' and r['perdida']>r['cota']:
        o.append(dict(H=r['H'],D=r['D'],k=r['k'],patron=r['patron'],exceso=r['perdida']/r['cota']-1,z=(r['perdida']-(r['cota']-r['D']*(r['k']-1)))/(r['D']*math.sqrt((r['k']-1)*(1-r['f']))/r['f']/20)))
g_('5_ruido',o)
# 2 digitos
from scipy.stats import beta
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
g=np.random.default_rng(0)
d=.025
for m in (50,150,300):   # mismo estado del generador que en la prueba original
    for p in (.5,.6,.7,.8,1.): g.binomial(m,p,20000)
g.binomial(700,.01,(20000,16)); g.binomial(300,.05,(20000,16))
X,y=load_digits(return_X_y=True); o=g.permutation(len(X)); X,y=X[o],y[o]
warnings.simplefilter('ignore')
M=LogisticRegression(C=.01,max_iter=300).fit(X[:600],y[:600]); W=M.coef_
S=np.einsum('ij,cj->ic',X,W,optimize=False)+M.intercept_; r=S.argmax(1)
g_('2_modelo',dict(acierto=float((r[1200:]==y[1200:]).mean()),coincide_BLAS=bool((r==(X@W.T+M.intercept_).argmax(1)).all())))
orden=np.argsort(-(W.std(0)*X[:600].std(0))); sup=lambda k,n,a: 1. if k>=n else float(beta.ppf(1-a,k+1,n-k))
g_('2_13fallos',dict(sup_1regla32=sup(13,300,d/32),sup_corrigiendo_3_riesgos=sup(13,300,d/96)))
o=[]
for k in (12,16,20,24,28,32):
    Z=X[:,orden[:k]]; b=None
    for C in (.01,.1,1):
        h=LogisticRegression(C=C,max_iter=300).fit(Z[:600],r[:600]); e=int((h.predict(Z[600:1200])!=r[600:1200]).sum())
        if b is None or e<b[0]: b=(e,C,h)
    q=b[2].predict(Z[1200:])!=r[1200:]; n1=int(q[:300].sum())
    o.append(dict(k=k,ahorro=1-k/64,C=b[1],fallos300=n1,sup=sup(n1,300,d/32),resto_fallo=float(q[300:].mean())))
g_('2_rival_reentrenado',o)
g_('segundos',time.time()-t0)

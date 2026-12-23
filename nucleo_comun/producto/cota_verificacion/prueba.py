import numpy as np, itertools, json, time, sys
from math import comb
from fractions import Fraction as Fr
from collections import Counter
t0=time.time(); R={}
def guarda(k,v): R[k]=v; json.dump(R,open('resultados.json','w'),indent=1); print(k,v,round(time.time()-t0,1),flush=True)
# ---- verificador independiente del solver: ¿hay S con |S|<=k que toque todos los bloques?
def toca(F,k,nod):
    nod[0]+=1
    if not F: return frozenset()
    if k==0: return None
    for i in min(F,key=len):
        r=toca([B for B in F if i not in B],k-1,nod)
        if r is not None: return r|{i}
    return None
def minimo(F):
    k=0
    while True:
        r=toca(F,k,[0])
        if r is not None: return k,r
        k+=1
def minimales(F):
    F=sorted(set(F),key=lambda b:(len(b),sorted(b))); o=[]
    for b in F:
        if not any(a<=b for a in o): o.append(b)
    return o
def critica(F):   # quita gemelos mientras el minimo no baje
    k=minimo(F)[0]; F=list(F)
    for b in list(F):
        G=[a for a in F if a!=b]
        if toca(G,k-1,[0]) is None: F=G
    return k,F
def disjuntos(F):
    o=[];u=frozenset()
    for b in F:
        if not b&u: o.append(b);u|=b
    return o,u
rng=np.random.default_rng(3)
# ---- 1
viol=0; casos=0; raz=[]; tam=[]; peorU=0
for n,rep in((5,150),(6,60)):
    for _ in range(rep):
        p=rng.choice([.1,.3,.5]); f=rng.random(2**n)<p; x=int(rng.integers(2**n))
        F=[frozenset(i for i in range(n) if (x^y)>>i&1) for y in range(2**n) if f[y]!=f[x]]
        if not F: continue
        M=minimales(F); C,K=critica(M); s=max(map(len,K)); b=comb(C-1+s,s)
        # comprobación por fuerza bruta directa de C
        C2=min(k for k in range(n+1) for S in itertools.combinations(range(n),k) if all(f[y]==f[x] for y in range(2**n) if all((x^y)>>i&1==0 for i in S)))
        D,U=disjuntos(M); sD=max(map(len,D)); viol+=(C!=C2)+(len(K)>b)+(len(U)>sD*len(D))+(len(D)>C); casos+=1; raz.append(len(K)/b); tam.append(len(K)); peorU=max(peorU,len(U)/C)
umb={}
for n,s in((5,2),(6,3),(7,3)):
    F=[frozenset(c) for c in itertools.combinations(range(n),s)]; C,K=critica(F); umb[f'{n},{s}']=(C,len(K),comb(C-1+s,s))
guarda('1',dict(casos=casos,violaciones=viol,gemelos_mediana=float(np.median(tam)),gemelos_max=max(tam),fraccion_cota_media=float(np.mean(raz)),peor_U_sobre_C=peorU,umbral=umb))
# ---- 2a exacto. x=3 bits, P racional al azar; lectura: bit0 y luego bit1 o bit2 segun bit0 (adaptativa) o fija {0,1}
peor=[]
for t in range(20):
    w=[int(v) for v in rng.integers(1,9,8)]; W=sum(w); P=[Fr(v,W) for v in w]; f=[int(v) for v in rng.integers(0,2,8)]
    for modo in(0,1):
        hoja=[(x&1,(x>>(1+(modo and x&1)))&1) for x in range(8)]; H=sorted(set(hoja)); n=3
        ph={h:sum(P[x] for x in range(8) if hoja[x]==h) for h in H}
        py={(h,y):sum((P[x] for x in range(8) if hoja[x]==h and f[x]==y),Fr(0)) for h in H for y in(0,1)}
        Q=Counter()
        for ys in itertools.product((0,1),repeat=len(H)):
            g=dict(zip(H,ys)); pr=Fr(1)
            for h in H: pr*=py[h,g[h]]/ph[h]
            if pr==0: continue
            p2=[P[x]*ph[hoja[x]]/py[hoja[x],f[x]] if g[hoja[x]]==f[x] else Fr(0) for x in range(8)]
            assert sum(p2)==1
            for m in itertools.product(range(8),repeat=n):
                q=pr
                for x in m: q*=p2[x]
                if q: Q[m]+=q
        tv=Fr(0);gem=Fr(0)
        for m in itertools.product(range(8),repeat=n):
            p=P[m[0]]*P[m[1]]*P[m[2]]; tv+=max(p-Q[m],0)
            if any(hoja[a]==hoja[b] and f[a]!=f[b] for a,b in itertools.combinations(m,2)): gem+=p
        peor.append((tv<=gem,float(tv),float(gem)))
guarda('2a',dict(casos=len(peor),violaciones=sum(not a for a,_,_ in peor),tv_media=float(np.mean([a[1] for a in peor])),gemelo_medio=float(np.mean([a[2] for a in peor]))))
# ---- 2b
o=[]
for b in(12,16,20):
    M=2**b
    for m in(.5,1,2,4):
        n=int(m*M**.5); T=400; d=0
        for _ in range(T):
            s=rng.integers(0,M,n)*2+rng.integers(0,2,n); u=np.unique(s); d+=bool((np.diff(u//2)==0).any())
        # exacta: ninguna celda con ambas etiquetas ~ exp(-n(n-1)/(4M)); cota de union n(n-1)/(4M)
        c=n*(n-1)/4/M; e=1-np.exp(-c); o.append(dict(bits=b,n=n,visto=d/T,aprox=round(e,3),techo=round(min(1,c),3),z=round((d/T-e)/max((e*(1-e)/T)**.5,1e-9),1)))
guarda('2b',o)
# ---- 3
from sklearn.datasets import load_digits
from sklearn.tree import DecisionTreeClassifier
X,y=load_digits(return_X_y=True); ix=np.random.default_rng(11).permutation(len(X)); tr,ex=ix[:898],ix[898:]
for nombre,ml in(('hojas_20',20),('hojas_todas',None)):
    T=DecisionTreeClassifier(max_leaf_nodes=ml,random_state=0).fit(X[tr],y[tr]); a=T.tree_; hojas=[]
    def baja(v,c):
        if a.children_left[v]<0: hojas.append((int(a.value[v][0].argmax()),c)); return
        i=int(a.feature[v]);u=a.threshold[v];lo,hi=c.get(i,(-np.inf,np.inf))
        baja(a.children_left[v],{**c,i:(lo,min(hi,u))}); baja(a.children_right[v],{**c,i:(max(lo,u),hi)})
    baja(0,{}); r=[]; fuera=0
    for j in ex[:300]:
        if time.time()-t0>24: break
        x=X[j]; resp=int(T.predict(x[None])[0]); camino={int(a.feature[v]) for v in T.decision_path(x[None]).indices if a.children_left[v]>=0}
        F=minimales([frozenset(i for i,(lo,hi) in c.items() if not lo<x[i]<=hi) for h,c in hojas if h!=resp]); assert all(F)
        # conjunto implicito: añade solo el gemelo que falta
        G=[];S=frozenset();k=0;t=time.time()
        while True:
            falta=next((b for b in F if not b&S),None)
            if falta is None: break
            G.append(falta)
            while (S:=toca(G,k,[0])) is None: k+=1
            if time.time()-t>1: k=None;break
        if k is None: fuera+=1; continue
        tb=time.time()-t; nod=[0]; t=time.time(); ok=toca(G,k-1,nod) is None; tv=time.time()-t; assert ok
        D,U=disjuntos(F); s=max(map(len,G)); s_=sorted(S)
        # borrado voraz desde el camino (minimal por inclusión)
        Z=set(camino)
        for i in sorted(camino):
            if all(b&(Z-{i}) for b in F): Z-={i}
        r.append((len(camino),k,len(Z),len(D),len(U),len(G),s,nod[0],tb*1e3,tv*1e3,len(F),comb(k-1+s,s)))
    A=np.array(r,float); q=lambda c:[round(float(v),3) for v in np.percentile(A[:,c],[50,95,100])]
    guarda('3_'+nombre,dict(hojas=len(hojas),acierto_arbol=float((T.predict(X[ex])==y[ex]).mean()),resueltas=len(r),sin_resolver=fuera,medias=dict(camino=A[:,0].mean(),minimo=A[:,1].mean(),borrado=A[:,2].mean(),suelo_disjunto=A[:,3].mean(),techo_disjunto=A[:,4].mean()),
      camino_ya_minimo=float((A[:,0]==A[:,1]).mean()),borrado_es_minimo=float((A[:,2]==A[:,1]).mean()),suelo_disj_exacto=float((A[:,3]==A[:,1]).mean()),gemelos=q(5),s=q(6),nodos=q(7),ms_buscar=q(8),ms_verificar=q(9),bloques=q(10),cota_bollobas=q(11),violaciones=int((A[:,5]>1e9).sum())))
# ---- 4 desde datos: pixeles voraces hasta no ver gemelos; la respuesta es la etiqueta
def gem(S,I):
    c={}
    for i in I: c.setdefault(tuple(X[i,S]),[]).append(y[i])
    return sum(len(v)*(len(v)-1)//2-sum(m*(m-1)//2 for m in Counter(v).values()) for v in c.values())
S=[];tray=[]
while not S or tray[-1][1]:
    g=[(gem(S+[p],tr),p) for p in range(64) if p not in S]; m,p=min(g); S.append(p); tray.append((len(S),m))
from sklearn.neighbors import KNeighborsClassifier
ac=float(KNeighborsClassifier(1).fit(X[tr][:,S],y[tr]).score(X[ex][:,S],y[ex])); a64=float(KNeighborsClassifier(1).fit(X[tr],y[tr]).score(X[ex],y[ex]))
guarda('4',dict(pixeles=[int(p) for p in S],gemelos_por_paso=tray,acierto_examen=ac,acierto_64=a64,gemelos_en_examen=gem(S,ex),gemelos_en_todo=gem(S,range(len(X)))))

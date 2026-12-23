"""Núcleo general mejorado (sin conocimiento propio): parada óptima ajustada con árboles potenciados sobre los rasgos de cada adaptador, siguiendo la acción habitual."""
from comun import *
from sklearn.ensemble import HistGradientBoostingClassifier as HC, HistGradientBoostingRegressor as HR
def caminos(ad,casos,tope=99,desde=1):
    L=[]
    for i in casos:
        n=N.Nodo(ad,ad.inicio(i),0,0.); c=[n]
        while n.acc and len(c)<=tope: n=n.hijo(ad,n.acc[0][0]); c.append(n)
        c=c[desde:]; L.append((np.array([m.x for m in c],'f4'),np.array([m.g for m in c]),np.array([m.f for m in c]),not c[-1].acc))
    return L
class LS:
    def __init__(s,lam,vueltas=6): s.lam,s.v=lam,vueltas
    def fit(s,L,p=None):
        X=np.vstack([l[0] for l in L]); G=np.concatenate([l[1] for l in L]); F=np.concatenate([l[2] for l in L]); fin=np.zeros(len(X),bool); k=np.cumsum([len(l[0]) for l in L])-1; fin[k]=True
        s.p=p or HC(max_iter=100,learning_rate=.06,max_leaf_nodes=8,min_samples_leaf=20,l2_regularization=5,random_state=0).fit(X,F)
        pr=s.lam*s.p.predict_proba(X)[:,1]; seguro=np.concatenate([[False]*(len(l[0])-1)+[l[3]] for l in L]); pr[seguro]=s.lam*F[seguro]; V=pr.copy(); i=np.flatnonzero(~fin); dc=G[i+1]-G[i]
        for t in range(s.v): s.c=HR(max_iter=50,learning_rate=.12,max_leaf_nodes=8,min_samples_leaf=20,random_state=0).fit(X[i],dc+V[i+1]); V=pr.copy(); V[i]=np.minimum(pr[i],s.c.predict(X[i]))
        return s
    def aplica(s,L):
        X=np.vstack([l[0] for l in L]); st=s.lam*s.p.predict_proba(X)[:,1]<=s.c.predict(X); C=np.zeros(len(L));F=np.zeros(len(L));o=0
        for r,l in enumerate(L):
            n=len(l[0]); z=st[o:o+n].copy(); z[-1]=True; k=z.argmax(); C[r]=l[1][k];F[r]=l[2][k]; o+=n
        return C,F

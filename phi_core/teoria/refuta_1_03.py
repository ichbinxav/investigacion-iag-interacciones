"""Refutador 1, trabajo 03. Kappa tal como esta enunciada, ordena bien las piezas? Y el enchufe usa kappa?"""
import os, sys, math, importlib.util, numpy as np
d=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location('s',d+'/03_sexto.py'); X=importlib.util.module_from_spec(s); s.loader.exec_module(X)
D=lambda q,p:sum(a*math.log2(a/b) for a,b in((q,p),(1-q,1-p)) if a>0)
print('kappa(q=.01,q0=.3)=%.3f  kappa(q=.5,q0=.3)=%.3f: la que casi nunca encaja tiene MAS kappa'%(D(.01,.3),D(.5,.3)))
# AUC de kappa verdadera y de q, sobre los mismos universos: 'encaja' = la tabla real esta en la orbita
mundo,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); O=[]; orig=X.Memoria.pesos
def pesos(s,modo,tipo,qr=None):
    w=orig(s,modo,tipo,qr)
    if modo=='global' and len(s.bib): s.ult=(w[:-1].copy(),[len(o)/3**9 for o in s.bib],[sum(e for _,e in h) for h in s.h],list(s.bib)); O.append((s,)+s.ult)
    return w
X.Memoria.pesos=pesos; X.MODOS[:]=['nada','global']; X.CORTES[:]=[40]; Q=[];Kp=[];Ex=[]
for sem in range(a,b):
    O.clear(); R=X.secuencia(mundo,sem); vistos=set(); 
    for u,L,f in R:
        if u<6 or not L: continue
        g=f['q_global']; o=next(z for z in O if len(z[1])==L and np.allclose(z[1],[x for x,_ in g])); y=[e for _,e in g]
        Q+=list(zip(o[1],y)); Kp+=[(D(q,p) if q>p else 0.,e) for q,p,e in zip(o[1],o[2],y)]; Ex+=list(zip(o[3],y))
print(mundo,'piezas',len(Q),'AUC tasa suavizada %.3f | kappa %.3f | contar exitos %.3f'%(X.auc(Q),X.auc(Kp),X.auc(Ex)))

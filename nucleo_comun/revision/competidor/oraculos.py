"""Oráculos descriptivos en el examen y rivales sin aprendizaje; se lanza después de los seis finales."""
from modelos2 import *
from v2 import matriz
def orac(C,F,r):
    lo,hi=0,1e7
    for _ in range(60):
        m=(lo+hi)/2; k=(C+m*F).argmin(0); f=F[k,np.arange(C.shape[1])].mean(); lo,hi=(m,hi) if f>r else (lo,m)
    k=(C+hi*F).argmin(0); return round(float(C[k,np.arange(C.shape[1])].mean()),3),round(float(F[k,np.arange(C.shape[1])].mean()),4)
for nom in ('des','exa'):
    Q=lee(nom); C,F=fijo(Q); print(nom,'selector tamaño',orac(C,F,0),orac(C,F,.02),'fijos',C.mean(1).round(1),F.sum(1))
    CD=np.array([np.pad(np.cumsum(q['tok'][q['orden']]),(0,10-len(q['orden'])),mode='edge') for q in Q]).T; FD=np.array([[not q['hace']<=set(q['orden'][:k+1]) for k in range(10)] for q in Q]).T
    print(nom,'documentos orden enlace',orac(CD,FD,0),orac(CD,FD,.02),'solo evidencia',round(float(np.mean([sum(q['tok'][j] for j in q['hace']) for q in Q])),1))
    ad=B.app('votos'); X=B.reparto('votos',ad)[nom=='exa']; M,L,S,FV,U=matriz(ad,X); C=np.arange(1,65)[:,None]+np.zeros((1,len(U))); FV=FV.T.astype(float); FV[np.arange(64)[:,None]>U[None]]=1
    print(nom,'votos',orac(C,FV,0),orac(C,FV,.01))

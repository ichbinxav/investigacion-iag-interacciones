from modelos2 import *
Q=lee('des')
def orac(C,F,r):
    lo,hi=0,1e7
    for _ in range(60):
        m=(lo+hi)/2; k=(C+m*F).argmin(0); f=F[k,np.arange(C.shape[1])].mean(); lo,hi=(m,hi) if f>r else (lo,m)
    k=(C+hi*F).argmin(0); return round(C[k,np.arange(C.shape[1])].mean(),1),F[k,np.arange(C.shape[1])].mean().round(4)
C,F=fijo(Q); print('selector, elegir tamaño',orac(C,F,0),orac(C,F,.02))
print('selector, solo frases de evidencia',np.mean([sum(w for w,u in zip(q['ts'],q['ids']) if u in q['ev'])+sum(q['tt'][j] for j in {j for j,_ in q['ev']}) for q in Q]).round(1))
K=10; CD=np.array([np.pad(np.cumsum(q['tok'][q['orden']]),(0,K-len(q['orden'])),mode='edge') for q in Q]).T; FD=np.array([[not q['hace']<=set(q['orden'][:k+1]) for k in range(K)] for q in Q]).T
print('documentos, parar en orden por enlace',orac(CD,FD,0),orac(CD,FD,.02)); print('documentos, solo evidencia',np.mean([sum(q['tok'][j] for j in q['hace']) for q in Q]).round(1))

"""Auditoria 26. Compra de encargos enteros con primera ronda del 75 % y despues bloques eligiendo los que tienen mas imagenes sin decidir (forma de LII segun auditoria/16).
Uso: lii.py votos.npz"""
import sys,numpy as np
z=np.load(sys.argv[1]);A,I,L=(z[k].astype(int) for k in 'AIL');NP,NI=2571,10000;o=np.argsort(A,kind='stable');X,Y=I[o].reshape(NP,200),L[o].reshape(NP,200)
P=np.bincount(I*10+L,minlength=NI*10).reshape(NI,10)
def compra(orden,ini,b):
    C=np.zeros((NI,10),int);f=P.sum(1);pend=np.array(orden);n=k=0
    while True:
        s=np.sort(C,1);ab=(s[:,-1]-s[:,-2]<=f);falta=ab[X[pend]].sum(1);j=np.argsort(-falta,kind='stable');j=j[falta[j]>0]
        if not len(j): break
        j=j[:b if k else int(ini*NP)];t=pend[j];np.add.at(C,(X[t].ravel(),Y[t].ravel()),1);np.subtract.at(f,X[t].ravel(),1);pend=np.delete(pend,j);n+=len(t);k+=1
    assert (P[np.arange(NI),C.argmax(1)]==P.max(1)).all();return NP-n,k
for ini,b in ((.75,128),(.2,515)):
    az=np.array([compra(np.random.default_rng(s).permutation(NP),ini,b) for s in range(20)]);print(f'primera {ini:.0%}, bloques de {b}: por id evita y rondas',compra(range(NP),ini,b),'| 20 al azar: media %.1f (%.1f %%), min %d, max %d, rondas %s'%(az[:,0].mean(),100*az[:,0].mean()/NP,az[:,0].min(),az[:,0].max(),sorted(set(az[:,1].tolist()))))

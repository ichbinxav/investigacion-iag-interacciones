import sys,numpy as np
from math import log,ceil
from garantia import *
print('Por separado, riesgo .05/29: media, minimo de documentos',ceil(log(29/D)/-log(1-M/U)))
for p in(.10,.05):
    r=[];n=1
    for k in range(4):
        while cp(k,n,D/29)>p:n+=1
        r.append(n)
    print(' cola',p,'con 0..3 fallos',r)
g=np.random.default_rng(0); peor=0
for t in range(20000):
    k=g.integers(2,9); p=g.dirichlet(np.ones(k)*g.choice([.1,1,5])); d=g.normal(size=k)*g.choice([.01,.1,1,5]); kl=np.log((p*np.exp(d)).sum())-(p*d).sum(); peor=max(peor,kl/(np.ptp(d)**2/8))
print('KL/(oscilacion^2/8), maximo en 20000 casos',peor)
Z=np.load(sys.argv[1]+'/wl28_salida/resultados3.npz'); L=Z['idioma']; den=np.isin(L,['en','es','zh','ko','ar','hi'])
for k in('mix_337','q5im','q4im'):
    x=Z['kl_'+k].mean(1); print(k,'KLx1000 max documento calibrado %.3f'%(1e3*x[den].max()),'| documentos de fuera por encima: %d de %d'%((x[~den]>x[den].max()).sum(),(~den).sum()),{str(l):int((x[L==l]>x[den].max()).sum()) for l in('fr','de','ja','ru','codigo')})
    print('   cota 95% de media de min(KL,.02), x1000',{str(l):round(1e3*cota(x[i],.02),2) for l in dict.fromkeys(L) for i in[np.flatnonzero(L==l)[np.unique(Z['grupo'][L==l],return_index=True)[1]]]})

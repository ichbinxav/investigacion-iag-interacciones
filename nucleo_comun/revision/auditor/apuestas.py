import sys,os,random,numpy as np; sys.dont_write_bytecode=True
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,B); os.chdir(B)
import nucleo as N; from scipy.stats import binom
from math import log
print('== riesgo real mínimo a partir del cual el capital crece (por debajo, auditar más NO ayuda)')
for r in (.001,.01,.02,.05,.1):
    u=[-log(1-k)/(log(1+k/r*(1-r))-log(1-k)) for k in(.1,.2,.4,.7)]; print('prometido',r,'umbral',round(min(u),4),'=',round(min(u)/r,1),'veces; por apuesta',[round(x,4) for x in u])
def corre(p,r,ks,n,rep,s0=0):
    g=np.random.default_rng(s0); f=g.random((rep,n))<p; W=np.zeros((rep,n))
    for k in ks: W+=np.exp(np.cumsum(np.where(f,log(1+k/r*(1-r)),log(1-k)),1))/len(ks)
    # valor exacto de una no-fallo: 1+k/r*(0-r)=1-k
    h=W>=20; ok=h.any(1); return ok.mean(), (np.median(h.argmax(1)[ok]+1) if ok.any() else None)
act=(.1,.2,.4,.7); chi=(.01,.03,.1,.3)
for nom,ks in (('actuales',act),('más pequeñas .01 .03 .1 .3',chi)):
    print('== apuestas',nom)
    for r,p in ((.01,.01),(.01,.02),(.01,.0344),(.01,.10),(.02,.04),(.02,.10),(.02,.27)):
        a,m=corre(p,r,ks,4000,1000); print('  prometido',r,'real',p,'avisa antes de 4000 casos AUDITADOS:',a,'mediana auditados',m)
print('== prueba de riesgo: probabilidad exacta de aceptar una política con riesgo justo por encima (tope delta/3=0.016667)')
for n,r in ((2316,.01),(708,.02),(315,.05)):
    F=[k for k in range(int(n*r)+1) if N.cota(k,n,.05/3)<=r]; print(n,r,'acepta hasta',max(F,default=-1),'fallos; prob.',binom.cdf(max(F,default=-1),n,r))
print('== casos repetidos 10 veces: 31 casos distintos x10, prometido 5 %, riesgo real 6 %: acepta con 0 fallos en 310?',N.cota(0,310,.05/3)<=.05,'prob. >=',.94**31)

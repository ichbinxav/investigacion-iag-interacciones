"""Suelo de lecturas y techo de ahorro (Teorema 3 del INFORME).
margenes: |distancia al umbral| / ruido de una lectura, uno por caso. riesgo: fallo medio admitido.
simetrica: fracción de casos cuyo lado contrario es igual de probable (1 = no se sabe hacia qué lado cae).
parte: fracción del gasto total proporcional a las lecturas. extra: gasto propio del método / gasto total."""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm
def suelo(margenes,riesgo,simetrica=1.):
    d=riesgo/simetrica
    if d>=.5: return 0.
    k=2*np.asarray(margenes,float)**2; k=np.maximum(k,1e-12)
    e=np.concatenate([np.geomspace(1e-14,1e-3,4000),np.linspace(1.001e-3,.5,6000)])
    pend=2*np.log((1-e)/e)+(1-2*e)/(e*(1-e))
    ef=lambda u:np.interp(-np.exp(u)*k,-pend,e)
    x=ef(brentq(lambda u:ef(u).mean()-d,-60,80))
    return float(simetrica*((1-2*x)*np.log((1-x)/x)/k).mean())
def fija(margenes,riesgo):
    m=np.asarray(margenes,float); return brentq(lambda n:norm.sf(np.sqrt(n)*m).mean()-riesgo,1e-9,1e15)
def techo(margenes,riesgo,simetrica=1.,parte=1.,extra=0.,rival=None):
    r=rival or fija(margenes,riesgo); s=suelo(margenes,riesgo,simetrica)
    return dict(rival=r,suelo=s,techo_total=parte*max(0,1-s/r)-extra)
if __name__=='__main__':
    for m in (1,.1,.01): print('margen',m,'riesgo 1%',techo([m],.01))
    for p in (.9,.7,.6,.55,.51):
        q=.01; print('votos p',p,round((1-2*q)*np.log((1-q)/q)/((2*p-1)*np.log(p/(1-p))),1))
    for r in (.05,.01,.001,1e-6,1e-12): print('riesgo',r,techo([.1],r)['techo_total'])
    print('simetrica 10%',techo([.1],.01,simetrica=.1,rival=fija([.1],.01)))
    print('parte 60%, extra 2%',techo([.1],.01,parte=.6,extra=.02))

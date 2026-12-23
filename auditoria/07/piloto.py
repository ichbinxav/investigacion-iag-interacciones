"""Piloto de revision: tabla de muestras, reglas de parada y garantia, con simulacion propia (numpy) sobre las formulas del programa."""
import importlib.util, numpy as np
from scipy.stats import binom, beta
s=importlib.util.spec_from_file_location('rev','agentes/piloto_revision/revision.py'); r=importlib.util.module_from_spec(s); s.loader.exec_module(r)
# formulas rehechas con scipy
def LS(k,n,a): return 1. if k>=n else beta.ppf(1-a,k+1,n-k)
def LI(k,n,a): return 0. if k==0 else beta.ppf(a,k,n-k+1)
from functools import lru_cache
LS=lru_cache(None)(LS); LI=lru_cache(None)(LI)
@lru_cache(None)
def cota(k,M,a,T,alfa,sens): n=a*T; p=min(1,max(LS(k,n,alfa),(k+1)/n)); return max(0,min(M*T,int(np.floor(n*p/(a/M*sens)+1e-9))-k))
dif=max(abs(cota(k,360,a,5,.04,se)-r.cota_errores(k,[(360,a)]*5,.04,se)) for k in range(6) for a in (10,34,60,200) for se in (.5,.7,.926)); print('diferencia maxima entre mi cuenta y la del programa:',dif)
print('== muestra al azar por dia para certificar el 2 % (400 casos, 40 dirigidos), segun controles detectados de 60; y con 60 al dia, cuantos graves se admiten')
for c in (60,57,54,51,48,44,35):
    se=LI(c,60,.01); pl=[next((a for a in range(1,361) if cota(k,360,a,5,.04,se)<=.02*1800),None) for k in range(3)]; adm=[k for k in range(8) if cota(k,360,60,5,.04,se)<=.02*1800]
    print(f'{c}/60: deteccion asegurada {100*se:.1f} %; muestra para 0/1/2 graves {pl}; con 60 al dia se admiten como mucho {max(adm) if adm else "ninguno, ni con 0"}')
print('== paradas (60 al dia, 2 %):',[next(k for k in range(60) if n and 1/(60/360)*LI(k,n,.01/5)*n/(360*t)*1>.02) for t,n in ((t,60*t) for t in range(1,6))])
g=np.random.default_rng(31337); N=8000
def sim(tasa,det,T=5,M=360,a=60,modo='normal',ctrl=60):
    E=g.binomial(M,tasa,(N,T)); sm=g.hypergeometric(E,M-E,a)
    if modo=='dias': d=np.where(g.random((N,T))<.5,min(1,det+.25),max(0,det-.25)); k=g.binomial(sm,d).sum(1); d2=np.where(g.random((N,T))<.5,min(1,det+.25),max(0,det-.25)); c=g.binomial(ctrl//10,d).sum(1)+g.binomial(ctrl//10,d2).sum(1)
    elif modo=='faciles': k=g.binomial(sm,det).sum(1); c=g.binomial(ctrl,min(1,det+.15),N)
    else: k=g.binomial(sm,det).sum(1); c=g.binomial(ctrl,det,N)
    quedan=E.sum(1)-k; memo={}; q=np.array([memo.setdefault((x,y),cota(x,M,a,T,.04,max(1e-9,LI(y,ctrl,.01)))) for x,y in zip(k.tolist(),c.tolist())]); cum=q<=.02*M*T
    return 100*(quedan>q).mean(),100*cum.mean(),100*(cum&(c>=48)).mean(),100*(cum&(quedan>.02*M*T)).mean()
print('== tasa real de graves, deteccion real, modo: % cota falsa | % CUMPLE | % CUMPLE y >=48/60 | % CUMPLE siendo falso que quede <=2 %')
for modo in ('normal','dias','faciles'):
    for tasa in ((.002,.004,.01,.03) if modo=='normal' else (.01,.022,.03)):
        for det in (.95,.8,.74,.58):
            if modo!='normal' and det in (.95,.74): continue
            print(modo,tasa,det,'%.2f | %.0f | %.0f | %.2f'%sim(tasa,det,modo=modo),flush=True)

import json,glob,os,sys,numpy as np
from scipy.stats import binom,beta
D='piloto_revision/pruebas/brutos/';R={}
for f in glob.glob(D+'*.json'): R.setdefault(os.path.basename(f).rsplit('_',1)[0],[]).extend(json.load(open(f)))
g=np.random.default_rng(777)
tot={'P':0,'L+':0}
for n in sorted(R):
    r=R[n];assert len({x['rep'] for x in r})==len(r)
    c={m:np.array([x[m]['coste'] for x in r],float) for m in('P','L+','L','A+','A','L0')}
    d=lambda a,b:round(100*(c[a].mean()/c[b].mean()-1),1)
    I=g.integers(0,len(r),(4000,len(r)));q=100*(c['P'][I].mean(1)/c['L+'][I].mean(1)-1)
    fa={m:max(np.mean([[u<x[m][k]['real'] for u in x[m][k]['cotas']] for x in r],0).round(4).tolist() for k in('cert_todos','cert_graves')) for m in c if m!='L0'}
    print(n,len(r),'L+/A+',d('L+','A+'),'L+/L',d('L+','L'),'P/L+',d('P','L+'),np.percentile(q,[2.5,97.5]).round(1),'abs',round((c['P']-c['L+']).mean(),1),'L0/L+',d('L0','L+'),'| fallo max por control',fa)
    if n.endswith('_1'):
        for m in tot: tot[m]+=c[m].mean()
print('suma coste medio 8 bancos',tot)
r=R['cifar_1'];print('fallo cert_todos por tipo control (reales, inventados, hallados, sin corregir)',{m:np.mean([[u<x[m]['cert_todos']['real'] for u in x[m]['cert_todos']['cotas']] for x in r],0).tolist() for m in('P','L+','L','A+','A')})
# recomputo cota propia
def ub(k,n,a): return 1 if k>=n else beta.ppf(1-a,k+1,n-k)
def lb(k,n,a): return 0 if k==0 else beta.ppf(a,k,n-k+1)
def cota(k,M,a,T,al,s):
    n=a*T;p=max(ub(k,n,al),(k+1)/n);return min(M*T,int(np.floor(n*p/(a/M*s)+1e-9))-k)
s=lb(60,60,.01);print('sens inf 60/60',s,[ (k,cota(k,360,60,5,.04,s)/1800) for k in range(4)]);
for ok in (57,48,35): print(ok,[round(cota(k,360,60,5,.04,lb(ok,60,.01))/1800,4) for k in range(4)])
print('P(<=1) a .2% y 1%',binom.cdf(1,300,.002),binom.cdf(1,300,.01))
print('umbral exito 48/60: cota con 0 graves',cota(0,360,60,5,.04,lb(48,60,.01))/1800, 'prob k=0 si tasa .2%, sens .8',binom.cdf(0,300,.0016))

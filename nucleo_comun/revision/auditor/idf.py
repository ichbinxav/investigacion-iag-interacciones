import sys,os,math,collections,json; sys.dont_write_bytecode=True
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,B); os.chdir(B)
import numpy as np, nucleo as N, banco as K, ad_documentos as A
from scipy.stats import beta
ad=K.app('documentos'); D,E=K.reparto('documentos',ad); r=.02
def frontera(ad,nom):
    R=K.raices(ad,E); fam=[K.regla(5,-1,c,'enlace') for c in np.linspace(.01,1.5,150)]; prev=None
    for p,(g,f,_) in zip(fam,N.mide_reglas(ad,fam,R)):
        t=(int(f.sum()),round(g.mean(),1))
        if t!=prev and f.mean()<=.025 and f.sum()>=18: print('   umbral %.2f fallos %d tasa %.4f coste %.1f'%(-p.d['umbral'],f.sum(),f.mean(),g.mean()))
        prev=t
def examina(ad,nom,sem=(0,)):
    R=K.raices(ad,E)
    for s in sem:
        p=N.aprende(ad,D,r,semilla=s); g,f,_=N.mide(ad,p,R); print(nom,'semilla',s,p.d['tipo'],{k:p.d[k] for k in('rasgo','umbral','accion') if k in p.d},'coste %.2f fallos %d tasa %.4f'%(g.mean(),f.sum(),f.mean()),flush=True)
    for q,pr in K.rivales('documentos',ad,K.raices(ad,D),r).items():
        a,b,_=N.mide(ad,pr,R); print('  ',q,'coste %.2f fallos %d umbral %s'%(a.mean(),b.sum(),pr.d.get('umbral')),'núcleo/rival',[round(x,4) for x in K.razon(g,a)])
if sys.argv[1]=='orig': examina(ad,'idf original'); print('frontera en el examen (a posteriori):'); frontera(ad,'orig')
if sys.argv[1]=='dev':
    df=collections.Counter(w for i in D for d,t in zip(ad.R[i]['d'],ad.R[i]['t']) for w in set(A.pal(t+' '+d))); M=sum(len(ad.R[i]['d']) for i in D)
    ad.idf=lambda w: math.log(1+(M-df[w]+.5)/(df[w]+.5)); ad.memo={}; examina(ad,'idf solo desarrollo')

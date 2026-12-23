"""Documentos: D1 y D2 con evaluación propia (tokens y evidencia leídos del banco) y estabilidad con otras particiones. Uso: docs.py base | docs.py D1|D2 semilla"""
import sys, os, json, gzip, hashlib, pickle, time, numpy as np
from scipy.stats import beta
AQ=os.getcwd(); NC=os.path.abspath('../..'); CO=NC+'/revision/competidor'; sys.path[:0]=[NC,CO]
from ls import LS, caminos; from modelos2 import Unidad, lee; import nucleo as N, banco as B
RAW=[json.loads(l) for l in gzip.open(NC+'/datos/documentos.jsonl.gz','rt')]; h=[int(hashlib.sha256(('nucleo-comun-20261223-'+r['id']).encode()).hexdigest(),16)&1 for r in RAW]
D=[i for i,x in enumerate(h) if x==0]; E=[i for i,x in enumerate(h) if x==1]; cp=lambda k,n,d=.05: 1. if k>=n else float(beta.ppf(1-d,k+1,n-k))
ad=B.app('documentos'); LAM=[160e3,120e3,80e3,60e3,45e3,35e3,28e3,22e3,18e3,15e3,12e3]
def eva(i,S): r=RAW[i]; return sum(r['tok'][j] for j in S), int(not set(r['hace'])<=set(S))
def d1(o,X):
    out=[]
    for i in X:
        e=ad.inicio(i); n=0
        while True:
            a=ad.acciones(e)
            if not a: break
            if n:
                x=np.array([tuple(map(float,ad.rasgos(e)))+(float(n),a[0][1])],'f4')
                if o.lam*o.p.predict_proba(x)[0,1]<=o.c.predict(x)[0]: break
            e=ad.aplica(e,'enlace'); n+=1
        out.append(eva(i,e[1]))
    return np.array(out,float)
def d2e(o,t,Q):
    P=o.m.predict_proba(np.vstack([o.X(q) for q in Q]))[:,1]; k=0; out=[]
    for q in Q: n=len(q['tok']); p=P[k:k+n]; k+=n; out.append(eva(q['i'],[j for j in range(n) if p[j]/(RAW[q['i']]['tok'][j]+3)*50>=t]))
    return np.array(out,float)
def raz(a,b): i=np.random.default_rng(7).integers(0,len(a),(3000,len(a))); return a.sum()/b.sum(),*np.quantile(a[i].sum(1)/b[i].sum(1),[.025,.975])
def di(o): print(json.dumps(o,default=lambda x:round(float(x),4)),flush=True); open(AQ+'/docs.jsonl','a').write(json.dumps(o,default=float)+'\n')
if sys.argv[1]=='base':
    t0=time.time(); pol=N.Politica(**json.load(open(NC+'/politica_documentos.json'))); nu=[]
    for i in E: nu.append(eva(i,pol.corre(ad,N.Nodo(ad,ad.inicio(i),0,0.,False),False).e[1]))
    nu=np.array(nu,float); np.save(AQ+'/nucleo_docs_exa.npy',nu); hi=np.array([eva(i,RAW[i]['prior']) for i in E],float); di(dict(m='nucleo',exa=(nu[:,0].mean(),nu[:,1].sum()),historico=(hi[:,0].mean(),hi[:,1].sum())))
    ok,o=pickle.load(open(CO+'/final_D2.pkl','rb')); Q=lee('exa'); assert [q['i'] for q in Q]==E; z=d2e(o,o.T[ok],Q); di(dict(m='D2',exa=(z[:,0].mean(),z[:,1].sum()),cp=cp(int(z[:,1].sum()),len(E)),r=raz(z[:,0],nu[:,0]),r_hist=raz(z[:,0],hi[:,0]),seg=time.time()-t0))
    ok,o=pickle.load(open(CO+'/final_D1.pkl','rb')); z=d1(o,E[:200]); g=np.load(CO+'/final_D1_exa.npz')['g'][:200]; di(dict(m='D1 paso a paso, 200 primeros',iguales=int((z[:,0]==g).sum()),seg=time.time()-t0))
    L=caminos(ad,E); g,f=o.aplica(L); di(dict(m='D1',exa=(g.mean(),f.sum()),cp=cp(int(f.sum()),len(E)),r=raz(g,nu[:,0]),seg=time.time()-t0))
else:
    m,s=sys.argv[1],int(sys.argv[2]); t0=time.time(); p=np.random.default_rng(s).permutation(len(D)); k=len(D)//2; a,b=p[:k],p[k:]; nu=np.load(AQ+'/nucleo_docs_exa.npy'); mejor=None
    if m=='D1':
        L=caminos(ad,D); A=[L[i] for i in a]; K=[L[i] for i in b]; q=None
        for lam in LAM:
            o=LS(lam).fit(A,q); q=o.p; c,f=o.aplica(K)
            if cp(int(f.sum()),len(f),.025)>.02: break
            mejor=(lam,o,int(f.sum()))
        g,f=mejor[1].aplica(caminos(ad,E))
    else:
        Q=lee('des'); o=Unidad('documentos','hgb+et').fit([Q[i] for i in a]); K=[Q[i] for i in b]
        for k_,t in enumerate(o.T):
            if k_<20: continue                     # los primeros umbrales añaden casi todo y no fallan
            z=d2e(o,t,K)
            if cp(int(z[:,1].sum()),len(z),.025)>.02: break
            mejor=(k_,o,int(z[:,1].sum()))
        z=d2e(o,o.T[mejor[0]],lee('exa')); g,f=z[:,0],z[:,1]
    di(dict(m=m,particion=s,ajuste=mejor[0],fallos_cal=mejor[2],exa=(g.mean(),f.sum()),cp=cp(int(f.sum()),len(f)),r=raz(g,nu[:,0]),seg=time.time()-t0))

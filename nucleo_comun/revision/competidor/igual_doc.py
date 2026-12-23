"""Solo desarrollo: mismo reparto 55/45, misma semilla y mismo delta/3 que nucleo.aprende; cambia solo el aprendiz."""
from finales import *; import random, time
s=int(sys.argv[1]); t=time.time(); ad=B.app('documentos'); D,_=B.reparto('documentos',ad); p=N.aprende(ad,D,.02,semilla=s)
X=list(D); random.Random(s).shuffle(X); k=int(.55*len(X)); g,f,_=N.mide(ad,p,B.raices(ad,X[k:])); tn=time.time()-t
A=caminos(ad,X[:k]); K=caminos(ad,X[k:]); ms={}; q=None; res={}
def gen():
    global q
    for lam in LAM: m=LS(lam).fit(A,q); q=m.p; r=m.aplica(K); res[lam]=r; yield (lam,*r)
ok,tr=recorre(gen(),.02,.05/3); c=res[ok] if ok else N.mide(ad,N.REFERENCIA,B.raices(ad,X[k:]))[:2]
o=dict(semilla=s,nucleo=g.mean(),tipo=p.d['tipo'],f_nucleo=int(f.sum()),ls=c[0].mean(),f_ls=int(c[1].sum()),lam=ok,razon=c[0].mean()/g.mean(),seg_nucleo=tn,seg_ls=time.time()-t-tn); print(json.dumps(o,default=lambda x:round(float(x),3)))
open(os.path.join(AQUI,'igual_doc.jsonl'),'a').write(json.dumps(o,default=float)+'\n')

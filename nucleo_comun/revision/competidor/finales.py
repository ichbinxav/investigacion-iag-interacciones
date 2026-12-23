import sys, json
from modelos2 import *
from ls import *
from bayes import *
from v2 import matriz, corre
import v2
APP=dict(V1='votos',V2='votos',D1='documentos',D2='documentos',S1='selector',S2='selector'); DEL=.025
def mitades(n,fr): p=np.random.default_rng(777).permutation(n); h=int(fr*n); return p[:h],p[h:]
def recorre(pol,r,delta):                          # pol: [(nombre, costes, fallos)] de segura a barata
    tr=[];ok=None
    for nm,c,f in pol:
        u=N.cota(int(f.sum()),len(f),delta); tr.append((nm,float(c.mean()),int(f.sum()),len(f),u))
        if u>r: break
        ok=nm
    return ok,tr
LAM=[160e3,120e3,80e3,60e3,45e3,35e3,28e3,22e3,18e3,15e3,12e3]; TAU=[1e-4,3e-4,.001,.002,.003,.005,.007,.01,.013,.016,.02,.024,.028,.032,.036,.04]
def Tab(a,b): return np.array([[a,b]]*10)
def cal(m):
    r=B.RIESGO[APP[m]]; ad=B.app(APP[m]); D,_=B.reparto(APP[m],ad)
    if m=='V1':
        A=matriz(ad,D); tr=[]; ok=None; best=1e9
        for a in range(1,6):
            for b in range(a,6):
                c,f=corre(Tab(a,b),A); u=N.cota(int(f.sum()),len(f),DEL/15); tr.append(((a,b),float(c.mean()),int(f.sum()),len(f),u))
                if u<=r and c.mean()<best: best,ok=c.mean(),(a,b)
        return ok,tr,None
    if m=='V2':
        a,b=mitades(len(D),.4); D=np.array(D); o=Bayes('prot',15.).fit(ad,D[a]); E=o.error(D[b]); ok,tr=recorre(((t,*para(E,t)) for t in TAU),r,DEL); o.ad=None; return ok,tr,o
    a,b=mitades(len(D),.5)
    if m=='D1':
        L=caminos(ad,D); A=[L[i] for i in a]; K=[L[i] for i in b]; ms={}; p=None
        def g():
            nonlocal p
            for lam in LAM: ms[lam]=LS(lam).fit(A,p); p=ms[lam].p; yield (lam,*ms[lam].aplica(K))
        ok,tr=recorre(g(),r,DEL); return ok,tr,ms.get(ok)
    Q=lee('des'); o={'D2':lambda:Unidad('documentos','hgb+et'),'S1':lambda:Unidad('selector','hgb+et'),'S2':lambda:ParadaL('selector','log')}[m]().fit([Q[i] for i in a])
    C,F=o.curva([Q[i] for i in b],o.T); ok,tr=recorre(((k,C[k],F[k]) for k in range(len(o.T))),r,DEL); return ok,tr,o
def exa(m,ok,o):
    ad=B.app(APP[m]); _,E=B.reparto(APP[m],ad); r=B.RIESGO[APP[m]]
    if ok is None: g,f,_=N.mide(ad,N.REFERENCIA,B.raices(ad,E))
    elif m=='V1': g,f=corre(Tab(*ok),matriz(ad,E))
    elif m=='V2': o.ad=ad; g,f=para(o.error(E),ok)
    elif m=='D1': g,f=o.aplica(caminos(ad,E))
    else: C,F=o.curva(lee('exa'),[o.T[ok]] if m!='S2' else o.T[[ok]]); g,f=C[0],F[0]
    n,nf,_=N.mide(ad,N.Politica(**json.load(open(f'politica_{APP[m]}.json'))),B.raices(ad,E))
    return dict(metodo=m,ajuste=ok,n=len(E),coste=g.mean(),fallos=int(f.sum()),tasa=f.mean(),nucleo=n.mean(),fallos_nucleo=int(nf.sum()),entre_nucleo=B.razon(np.asarray(g),n)),np.asarray(g),np.asarray(f)
if __name__=='__main__':
    m=sys.argv[2]; pk=os.path.join(AQUI,f'final_{m}.pkl'); js=os.path.join(AQUI,f'final_{m}_{sys.argv[1]}.json')
    assert not os.path.exists(js),'ya hecho'
    if sys.argv[1]=='cal':
        ok,tr,o=cal(m); pickle.dump((ok,o),open(pk,'wb')); json.dump(dict(ajuste=ok,traza=tr),open(js,'w'),default=float); print(m,'elegido',ok); [print('  ',x[0],round(x[1],3),x[2],x[3],round(x[4],5)) for x in tr[-6 if m!='V1' else 0:]]
    else:
        import gzip; ok,o=pickle.load(open(pk,'rb') if os.path.exists(pk) else gzip.open(pk+'.gz')); d,g,f=exa(m,ok,o); np.savez_compressed(js[:-5]+'.npz',g=g,f=f); json.dump(d,open(js,'w'),default=float); print(json.dumps(d,default=lambda x:round(float(x),4)))

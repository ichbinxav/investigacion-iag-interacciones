import sys,json,time,math,random,subprocess,tempfile,os
sys.dont_write_bytecode=True
import numpy as np, warnings; warnings.filterwarnings('ignore')
T0=time.time(); R={}
def g(k,v): R[k]=v; json.dump(R,open('comprueba.json','w'),indent=1,ensure_ascii=False,default=float); print(round(time.time()-T0,1),k,json.dumps(v,ensure_ascii=False,default=float),flush=True)
r=json.load(open('../rebote/resultados.json')); a=[v['ahorro_propio_pct'] for s in r for v in s['r'].values()]; g('E',dict(n=len(a),media=np.mean(a),pierde=sum(x<0 for x in a)))
sys.path.insert(0,'../proporcion'); import productor as P, verificador as V
# D
pb=P.problema(n=3,dominio=[0,1],costes=1,tipo='umbrales',filas=[dict(i=[0,1,2],w=[1,1,1],t=2)])
cb=P.certifica(pb,'1',[(0,1),(1,1)]); cb2=cb.replace(b'[0,1],[1,1]',b'[0,1.0],[1,1]'); assert cb!=cb2
def js(p,c):
    with tempfile.NamedTemporaryFile('w',delete=False,suffix='.jsonl') as f: f.write(json.dumps([p.decode(),c.decode()]))
    o=subprocess.run(['node','../proporcion/verificador.js','--lote',f.name],capture_output=True,text=True).stdout; os.unlink(f.name); return o.strip()
g('D',dict(normal=[V.verifica(pb,cb),js(pb,cb)],con_1punto0=[V.verifica(pb,cb2),js(pb,cb2)]))
# C
from sklearn.datasets import load_digits; from sklearn.linear_model import LogisticRegression
D=load_digits(); X=D.data.astype(int); pe=np.random.default_rng(0).permutation(len(X)); tr,ex=pe[:900],pe[900:1050]
m=LogisticRegression(C=.01,max_iter=300).fit(X[tr],D.target[tr]); W=np.rint(m.coef_*1000).astype(np.int64); b=np.rint(m.intercept_*1000).astype(np.int64)
ad=[len(P.lee_argmax(X[i],W,b,16)[1]) for i in ex]
cnt=np.zeros(64)
for i in tr[:300]:
    l=P.lee_argmax(X[i],W,b,16)[1]
    for q,(j,_) in enumerate(l): cnt[j]+=1-q/64
O=dict(informe=np.argsort(-W.std(0)),peso_por_dispersion=np.argsort(-W.std(0)*X[tr].std(0)),rango_pesos=np.argsort(-(W.max(0)-W.min(0))),frecuencia_del_adaptativo=np.argsort(-cnt))
z=dict(adaptativo=np.mean(ad))
for k,o in O.items(): q=[len(P.lee_argmax(X[i],W,b,16,o)[1]) for i in ex]; z[k]=[np.mean(q),1-np.mean(ad)/np.mean(q),int((np.array(ad)>q).sum())]
g('C',z)
# B
rg=random.Random(3); t=time.time(); n_=0; mal=[]
while time.time()-t<7:
    w=rg.randint(2,6); k=rg.randint(1,w); n=rg.randint(w+1,16); p=rg.random(); x=[int(rg.random()<p) for _ in range(n)]
    res,le=P.lee_ventanas(x,w,k); q=dict(n=n,dominio=[0,1],costes=1,tipo='ventanas',ancho=w,k=k)
    if len(le)==n: continue
    L=P.suelo(q,res,dict(le))['L']; C=P.suelo(q,res,dict(enumerate(x)))['L']; n_+=1
    if L!=C: mal.append((n,w,k,x,sorted(dict(le)),L,C))
mal.sort(key=lambda v:v[0]); g('B',dict(casos=n_,distintos=len(mal),menores=mal[:3]))
# A
exec(open('../mapa/prueba.py').read().split('out=[]')[0])
prev=json.load(open('../mapa/prueba_a.json'))
for pr in prev:
    p0,p1,Nf=pr['p0'],pr['p1'],pr['fijo']; s={}
    for mir in (3,5):
        best=None
        for fa in (1.15,1.35):
            bl=math.ceil(Nf*fa/mir); N=bl*mir; L,U,c=limites(p0,p1,99,99,N)
            if corre(p0,L,U,N,bl,c)[0]>.048 or 1-corre(p1,L,U,N,bl,c)[0]>.048: continue
            d=wald(p0,p1,bl,N); e=[corre(p,*d) for p in (p0,p1)]; E_=[e[0][1],e[1][1]]
            if best is None or sum(E_)<sum(best['casos']): best=dict(N=N,casos=E_,riesgos=[e[0][0],1-e[1][0]])
        if best: w=pr['wald_25']['casos']; best['ahorro_restante']=[1-w[0]/best['casos'][0],1-w[2]/best['casos'][1]]
        s[mir]=best
    g(f'A {p0}/{p1}',s)

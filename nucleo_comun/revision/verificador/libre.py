"""Dígitos: recorrido, rivales y calibración propios. Uso: libre.py semilla…  (solo la clase Digitos/Modelo es ajena)."""
import sys, os, json, random, time, numpy as np
from scipy.stats import beta
from sklearn.datasets import load_digits
NC=os.path.abspath('../..'); sys.path[:0]=[NC,NC+'/integraciones/libre']; import nucleo as N, ad_digitos as A
X,y=load_digits(return_X_y=True); G={d['semilla']:d for d in map(json.loads,open(NC+'/integraciones/libre/examen.jsonl'))}
cp=lambda k,n,d: 1. if k>=n else float(beta.ppf(1-d,k+1,n-k))
def tray(ad,casos,acc):                            # sigue siempre una acción: por paso, coste, fallo y rasgos
    C=[];F=[];R=[]
    for c in casos:
        e=(int(c),0); g=0; cs=[0];fs=[ad.fallo(e)];rs=[ad.rasgos(e)+[0]]
        while ad.acciones(e): g+=dict(ad.acciones(e))[acc]; e=ad.aplica(e,acc); cs.append(g);fs.append(ad.fallo(e));rs.append(ad.rasgos(e)+[len(cs)-1])
        C.append(cs);F.append(fs);R.append(rs)
    return np.array(C),np.array(F),np.array(R)
def para(T,v,u): s=v>=u; s[:,-1]=True; t=s.argmax(1); i=np.arange(len(t)); return T[0][i,t],T[1][i,t]
def calib(T,v,delta,cuant=60):
    b=(np.inf,T[0][:,-1].mean())
    for u in np.unique(np.quantile(v,np.linspace(0,1,cuant)))[::-1]:
        g,f=para(T,v,u)
        if cp(int(f.sum()),len(f),delta)>.05: break
        if g.mean()<b[1]: b=(u,g.mean())
    return b[0]
for s in map(int,sys.argv[1:]):
    t0=time.time(); p=np.random.default_rng(s).permutation(len(X)); mod,pol,ex=p[:500],p[500:1400],p[1400:]; assert not (set(mod)&set(pol) or set(mod)&set(ex) or set(pol)&set(ex)) and len(ex)==397
    mo=A.Modelo(X[mod],y[mod]); ref=mo.puntua(X[mod],A.TODO).argmax(1)//mo.k; ad=A.Digitos(mo,X,A.orden_fijo(mo,X[mod],ref)); g=G[s]; o=dict(semilla=s)
    # ¿miran los rasgos o las acciones algo no leído? Destruyo los píxeles no leídos en 40 subconjuntos
    if s<5:
        rng=np.random.default_rng(s); mal=0; c=ex[:60]
        for _ in range(40):
            m=int(rng.integers(0,A.TODO)); X2=X[c].copy(); no=np.setdiff1d(np.arange(64),A.PIX[m]); X2[:,no]=rng.uniform(-50,50,(len(c),len(no))); a2=A.Digitos(mo,X2,ad.orden); q,r=ad.mira(m),a2.mira(m)
            mal+=int(not(np.array_equal(q[0][c],r[0]) and np.allclose(q[1][c],r[1],atol=1e-9) and all(np.array_equal(q[2][k][c],r[2][k]) for k in q[2])))
        o['subconjuntos_con_fuga']=mal
    P=g['politica']; Te={a:tray(ad,ex,a) for a in ('todos','par')}; Tp={a:tray(ad,pol,a) for a in ('todos','par')}
    if P['tipo']=='regla':
        T=Te[P['accion']]; c,f=para(T,P['signo']*T[2][:,:,P['rasgo']],P['umbral']); o['nucleo']=(c.mean(),f.mean())
    else: o['nucleo']=None
    o['nucleo_dicho']=(g['coste']['nucleo'],g['fallos']['nucleo'])
    q=pol.tolist(); random.Random(s).shuffle(q); Tq={a:tray(ad,q[495:],a) for a in ('todos','par')}
    for n,a,j,sg in (('R2','par',1,1),('R4','par',0,1),('R5','todos',1,1),('R6','todos',0,1),('R7','par',4,-1),('R8','todos',4,-1)):
        sv=lambda T: sg*(T[a][2][:,:,j] if not n in('R2','R5') else T[a][2][:,:,1])
        # R2/R5 usan confianza = rasgo 1; en examen.py la tercera fila de camino es x[c][1]
        c,f=para(Te[a],sv(Te),calib(Tp[a],sv(Tp),.05)); c2,f2=para(Te[a],sv(Te),calib(Tq[a],sv(Tq),.05/3)); o[n]=(c.mean(),f.mean()); o[n+'_presup_nucleo']=(c2.mean(),f2.mean())
    k={'R2':'R2_guiado_confianza','R4':'R4_guiado_estabilidad','R5':'R5_todos_confianza','R6':'R6_todos_estabilidad','R7':'R7_par_ganancia','R8':'R8_todos_ganancia'}
    o['iguales_a_lo_dicho']={n:bool(abs(o[n][0]-g['coste'][v])<1e-9 and abs(o[n][1]-g['fallos'][v])<1e-9) for n,v in k.items()}; o['seg']=time.time()-t0
    open('libre.jsonl','a').write(json.dumps(o,default=float)+'\n'); print(json.dumps(o,default=lambda x:round(float(x),3)),flush=True)

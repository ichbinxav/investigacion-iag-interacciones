"""Q07/Q08: 15 medidas elegidas por QR frente a medirlo todo, con EL MISMO numero total de disparos, muchas repeticiones
y rivales mejores: quitar medidas mudas, reparto A-optimo, y agrupar medidas compatibles (una lectura da 3 valores)."""
import numpy as np, json, pathlib, sys
np.seterr(all='ignore')   # avisos falsos de matmul en Accelerate (macOS); se comprueba abajo que todo es finito
from itertools import product
from scipy.linalg import qr, expm
AQUI=pathlib.Path(__file__).resolve().parent
I=np.eye(2); X=np.array([[0,1],[1,0]]); Y=np.array([[0,-1j],[1j,0]]); Z=np.diag([1,-1]); p=[I,X,Y,Z]
P=[np.kron(a,b) for a,b in product(p,repeat=2)][1:]; nom=[(a,b) for a,b in product(range(4),repeat=2)][1:]
states=[(I+s*a)/2 for a in p[1:] for s in [-1,1]]; R=[np.kron(a,b) for a,b in product(states,repeat=2)]
A=np.array([[np.trace(r@(1j*(h@o-o@h))).real for h in P] for r in R for o in P]); M=len(A)
idx=qr(A.T,pivoting=True)[2][:15]
utiles=np.flatnonzero(np.abs(A).sum(1)>1e-9)
# reparto A-optimo sobre filas (algoritmo multiplicativo): minimiza traza((A'WA)^-1)
w=np.zeros(M); w[utiles]=1/len(utiles)
for _ in range(3000):
    G=np.linalg.inv(A.T@(w[:,None]*A)); g=((A@G)**2).sum(1); w*=np.sqrt(g); w/=w.sum()
def traza(w): return float(np.trace(np.linalg.inv(A.T@(w[:,None]*A))))
wq=np.zeros(M); wq[idx]=1/15; wt=np.full(M,1/M); wu=np.zeros(M); wu[utiles]=1/len(utiles)
G=np.linalg.inv(A.T@(w[:,None]*A)); cert=float(((A@G)**2).sum(1).max()/np.trace(G)); assert np.isfinite(w).all()   # teorema de equivalencia: 1 = optimo
teor=dict(certificado_A_optimo=cert,filas=M,mudas=M-len(utiles),rango_qr=int(np.linalg.matrix_rank(A[idx])),
  traza_QR15=traza(wq),traza_todas=traza(wt),traza_utiles=traza(wu),traza_A_optimo=traza(w))
# agrupadas: estado r y base (a,b) => se leen a la vez aI, Ib, ab  (36*9 ajustes)
gr=[(ir,[ir*15+nom.index(t) for t in ((a,0),(0,b),(a,b))]) for ir in range(36) for a in range(1,4) for b in range(1,4)]
u=np.array([np.abs(A[f]).sum()>1e-9 for _,f in gr]); v=u/u.sum()
Ag=np.array([A[f] for _,f in gr])                                    # 324 x 3 x 15
for _ in range(2000):                                                # A-optimo entre ajustes agrupados
    G=np.linalg.inv(np.einsum('g,gij,gik->jk',v,Ag,Ag)); s=np.einsum('gij,jk,gik->g',Ag,G@G,Ag); v*=np.sqrt(s); v/=v.sum()
teor['traza_agrupado_A_optimo']=float(np.trace(np.linalg.inv(np.einsum('g,gij,gik->jk',v,Ag,Ag))))
print(teor)
def reparte(w,tot):
    n=np.floor(w*tot).astype(int); r=w*tot-n; k=int(round(tot-n.sum())); n[np.argsort(-r)[:k]]+=1; return n
met=['QR15','todas540','utiles','A_optimo','agrupado']
def ensayo(rng,shots,t,rep):
    err={m:[] for m in met}; ok={m:0 for m in met}; tot=shots*15
    for _ in range(rep):
        c=np.zeros(15); act=rng.choice(15,3,replace=False); c[act]=rng.choice([-1,1],3)*rng.uniform(.5,1,3)
        H=sum(a*h for a,h in zip(c,P)); U=expm(-1j*H*t); V=U.conj().T
        ep=np.array([np.trace(U@r@V@o).real for r in R for o in P]); em=np.array([np.trace(V@r@U@o).real for r in R for o in P])
        for m,ww in zip(met,(wq,wt,wu,w,None)):
            if m!='agrupado':
                n=reparte(ww,tot) if m not in('QR15','todas540') else np.where(ww>0,tot//int((ww>0).sum()),0)
                k=n>0; est=(rng.binomial(n[k],np.clip((1+ep[k])/2,0,1))-rng.binomial(n[k],np.clip((1+em[k])/2,0,1)))*2/n[k]/(2*t)
                q=np.sqrt(n[k]); e=np.linalg.lstsq(A[k]*q[:,None],est*q,rcond=None)[0]
            else:
                n=reparte(v,tot); AA=[];y=[]
                for (ir,f),nn in zip(gr,n):
                    if not nn: continue
                    d=[]
                    for E in (ep,em):
                        a,b,ab=E[f]; pr=np.clip(np.array([1+a+b+ab,1+a-b-ab,1-a+b-ab,1-a-b+ab])/4,0,1); k4=rng.multinomial(nn,pr/pr.sum())/nn
                        d.append(np.array([k4[0]+k4[1]-k4[2]-k4[3],k4[0]-k4[1]+k4[2]-k4[3],k4[0]-k4[1]-k4[2]+k4[3]]))
                    y.append((d[0]-d[1])/(2*t)*np.sqrt(nn)); AA.append(A[f]*np.sqrt(nn))
                e=np.linalg.lstsq(np.vstack(AA),np.concatenate(y),rcond=None)[0]
            err[m].append(np.linalg.norm(e-c)/np.linalg.norm(c)); ok[m]+=set(np.argsort(abs(e))[-3:])==set(act)
    return err,ok
sal=dict(teoria=teor,ensayos=[])
rep=int(sys.argv[1]); 
for shots,t in ((1000,.05),(10000,.05),(100000,.05),(1000,.2),(10000,.1)):
    med=[]; oks=np.zeros(5); 
    E={m:[] for m in met}
    for sem in range(5):
        e,o=ensayo(np.random.default_rng(100+sem),shots,t,rep)
        med.append([np.median(e[m]) for m in met]); oks+=[o[m] for m in met]
        for m in met:E[m]+=e[m]
    med=np.array(med); d=dict(disparos_por_fila=shots,t=t,ensayos=5*rep,mediana={m:round(float(np.median(E[m])),4) for m in met},
       aciertos_soporte={m:int(k) for m,k in zip(met,oks)},QR_gana_a_todas_en_semillas=int((med[:,0]<med[:,1]).sum()),
       razon_QR_todas_por_semilla=[round(float(x),3) for x in med[:,0]/med[:,1]],
       QR_mejor_que_todas_pareado=round(float(np.mean(np.array(E['QR15'])<np.array(E['todas540']))),3))
    print(d,flush=True); sal['ensayos'].append(d)
(AQUI/'salidas/a4_q07_q08.json').write_text(json.dumps(sal,indent=1))

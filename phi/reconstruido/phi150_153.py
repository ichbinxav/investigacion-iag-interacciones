"""PHI-150 a 153: RECONSTRUCCION hecha el 23-12-2026 a partir del texto del chat. No es el programa original.
Del chat: x' = a x + c x_previo + b sen(x) + u, 30 universos, 300 pasos (9.000 predicciones), biblioteca de 12 operadores.
Supuesto mio (el chat no lo dice): rangos de a, b, c; ruido 1e-5; entrada +-0,2; que 12 operadores son; tamano del cambio; regla de aviso.
El ruido se puede cambiar: RUIDO=1e-3 phi150_153.py ... Las partes llevan el ruido en el nombre.
Uso: phi150_153.py INICIO CUANTOS   (guarda una parte)   |   phi150_153.py junta"""
import numpy as np, sys, json, glob, os
from itertools import combinations
from math import comb
np.seterr(all='ignore')   # avisos falsos de matmul en Mac; abajo se comprueba que todo es finito
AQUI=os.path.dirname(os.path.abspath(__file__)); JUNTA=sys.argv[1]=='junta'; INI,N=(0,0) if JUNTA else map(int,sys.argv[1:3]); RUIDO=float(os.environ.get('RUIDO','1e-5')); ENT=.2; PASOS=300
NOM=['x','x_prev','x_prev2','x^2','x^3','x*x_prev','sen x','cos x','sen x_prev','x_prev^2','x_prev^3','1']; VERDAD=(0,1,6)
def ops(x,p,q): return np.stack([x,p,q,x*x,x**3,x*p,np.sin(x),np.cos(x),np.sin(p),p*p,p**3,np.ones_like(x)],-1)
SUB=[s for k in range(1,5) for s in combinations(range(12),k)]
def paso(w,x,p,u,r): return w[0]*x+w[1]*p+w[2]*np.sin(x)+u+RUIDO*r.normal()
def mundo(i):
    r=np.random.default_rng([150,i]); return r,np.array([r.uniform(.2,.6),r.uniform(.1,.3),r.uniform(.15,.4)])
def observa(w,n,amp,r,h=(0.,0.,0.)):
    X,Y=[],[]; x,p,q=h
    for _ in range(n):
        u=amp*r.uniform(-1,1); y=paso(w,x,p,u,r); X.append((x,p,q)); Y.append(y-u); x,p,q=y,x,p
    return X,Y,(x,p,q)
def ajusta(X,Y):
    """BIC de todos los modelos de 1 a 4 terminos, por grupos del mismo tamano. Devuelve modelos ordenados."""
    D=ops(*np.array(X).T); Y=np.array(Y); n=len(Y); esc=np.linalg.norm(D,axis=0); D=D/esc; R=[]
    for k in range(1,5):
        S=np.array([s for s in SUB if len(s)==k]); Q,T=np.linalg.qr(D[:,S].transpose(1,0,2)); c=np.einsum('mnk,n->mk',Q,Y)
        e=Y-np.einsum('mnk,mk->mn',Q,c); e-=np.einsum('mnk,mk->mn',Q,np.einsum('mnk,mn->mk',Q,e)); rss=(e**2).sum(1)
        for s,t,cc,v in zip(S,T,c,rss):
            if abs(np.diag(t)).min()>1e-9: R.append((n*np.log(v/n+1e-24)+k*np.log(n),tuple(map(int,s)),t,cc,esc[s]))
    R.sort(key=lambda z:z[0]); return R
def pesos(m): return np.linalg.solve(m[2],m[3])/m[4]
def predice(m,x,p,q): return ops(np.asarray(x,float),np.asarray(p,float),np.asarray(q,float))[...,list(m[1])]@pesos(m)
con={};ex=[];cub=0;otros=0;rm=[];retr=[];falsas=0;pasos_sin=0;lags=0
extra={'elegidos':[0]*4,'al azar, mismo rango amplio':[0]*4,'mas datos en el rango pequeno':[0]*4}; CUANTOS=(1,2,3,5)
for i in range(INI,INI+N):
    r,w=mundo(i); X,Y,h=observa(w,PASOS,ENT,r); M=ajusta(X,Y); m=M[0]; ok=m[1]==VERDAD; ex.append(ok); lags+=1 in m[1]
    if not ok: cub+=4 in m[1]; otros+=4 not in m[1]
    # prediccion autonoma: el modelo sigue solo, con las mismas entradas
    U=ENT*r.uniform(-1,1,PASOS); a=b=(0.,0.,0.); E=[]
    for u in U:
        ya=w[0]*a[0]+w[1]*a[1]+w[2]*np.sin(a[0])+u; yb=float(predice(m,*b))+u; E.append(ya+RUIDO*r.normal()-yb); a=(ya,a[0],a[1]); b=(yb,b[0],b[1])
    rm.append(float(np.sqrt(np.mean(np.square(E))))); assert np.isfinite(rm[-1])
    # PHI-152: aviso si el error de un paso pasa de 5 veces el tipico
    s=np.sqrt(np.mean((np.array(Y)-predice(m,*np.array(X).T))**2)); X0,Y0,h0=observa(w,1000,ENT,r,h)
    falsas+=int((np.abs(np.array(Y0)-predice(m,*np.array(X0).T))>5*s).sum()); pasos_sin+=1000
    w2=w.copy(); w2[r.integers(3)]*=r.choice([.7,1.3]); X1,Y1,_=observa(w2,100,ENT,r,h0)
    f=np.flatnonzero(np.abs(np.array(Y1)-predice(m,*np.array(X1).T))>5*s); retr.append(int(f[0]+1) if len(f) else 999)
    # PHI-153: experimentos nuevos. Cada uno son 2 pasos: llevar x al sitio elegido y mirar que sale
    for nom,sal in extra.items():
        rr=np.random.default_rng([153,i]); XX,YY=list(X),list(Y); H=h; MM=M
        for k in range(1,max(CUANTOS)+1):
            viv=[z for z in MM if z[0]<MM[0][0]+10][:12]; g=np.linspace(-2,2,41)
            if nom=='elegidos':
                if len(viv)<2: viv=MM[:2]
                pr=np.stack([predice(z,g,np.full(41,H[0]),np.full(41,H[1])) for z in viv]); obj=g[np.argmax(pr.max(0)-pr.min(0))]
            else: obj=rr.uniform(-1,1)*(2 if 'amplio' in nom else .3)
            u=obj-float(predice(MM[0],*H)); y=paso(w,H[0],H[1],u,rr); XX.append(H); YY.append(y-u); H=(y,H[0],H[1])
            y=paso(w,H[0],H[1],0.,rr); XX.append(H); YY.append(y); H=(y,H[0],H[1]); MM=ajusta(XX,YY)
            if k in CUANTOS: extra[nom][CUANTOS.index(k)]+=int(MM[0][1]==VERDAD)
        con[nom]=con.get(nom,0)+int(set(VERDAD)<=set(MM[0][1]))
if not JUNTA:
    json.dump(dict(ex=[bool(v) for v in ex],cub=cub,otros=otros,rm=rm,retr=retr,falsas=falsas,pasos_sin=pasos_sin,lags=lags,extra=extra,con=con),open(f'{AQUI}/parte_{RUIDO:g}_{INI}.json','w')); sys.exit()
for f in sorted(glob.glob(AQUI+f'/parte_{RUIDO:g}_*.json')):
    d=json.load(open(f)); ex+=d['ex'];cub+=d['cub'];otros+=d['otros'];rm+=d['rm'];retr+=d['retr'];falsas+=d['falsas'];pasos_sin+=d['pasos_sin'];lags+=d['lags'];N+=len(d['ex'])
    for k in extra: extra[k]=[a+b for a,b in zip(extra[k],d['extra'][k])]; con[k]=con.get(k,0)+d['con'][k]
p=np.mean(ex); print(f'RUIDO {RUIDO:g}'); print(f'PHI-150  estructura exacta: {100*p:.1f} % de {N} (el chat: 19 de 30 = 63,3 %); retardo incluido: {100*lags/N:.1f} % (chat 30/30)')
print(f'         probabilidad de sacar entre 17 y 21 de 30 con ese acierto: {100*sum(comb(30,k)*p**k*(1-p)**(30-k) for k in range(17,22)):.0f} %')
print(f'         error mediano de trayectoria: {np.median(rm):.2e} (chat 1,18e-5)')
print(f'PHI-151  de los fallos, usan termino cubico: {cub} de {cub+otros}')
retr=np.array(retr); print(f'PHI-152  cambio del 30 % en un coeficiente: detectados {int((retr<999).sum())} de {N}, retraso mediano {np.median(retr):.0f}, percentil 95 {np.percentile(retr,95):.0f}, maximo {retr.max()}; falsas alarmas {falsas} en {pasos_sin} pasos')
print('PHI-153  estructura exacta tras 1, 2, 3 y 5 experimentos mas (2 pasos cada uno):')
for k,v in extra.items(): print(f'         {k:32s}',[f'{100*z/N:.1f} %' for z in v],f'| con los tres terminos verdaderos, sobre o no alguno mas: {100*con[k]/N:.1f} %')

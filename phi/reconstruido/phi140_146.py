"""PHI-140 y PHI-146: RECONSTRUCCION del 23-12-2026 con las recetas de la historia pegada. No es el programa original.
De la historia: PHI-140, y=0,6a+0,2b^2+ruido pasa a sumar 0,35ab. PHI-146, 30 redes: anillo 320, cuadricula 640, irregular 480 conexiones.
Deducido: 320=10x16x2, 640=10x16x4 (cuadricula 4x4 que se cierra sobre si misma), 480=10x16x3; y 96.000 = 30x16x200 pruebas.
Supuesto mio: rangos de entradas y coeficientes, ruido y cuantos datos de aprendizaje."""
import numpy as np
from itertools import combinations
np.seterr(all='ignore')
# ---------- PHI-140
def bib(a,b): return np.stack([a,b,a*a,b*b,a*b,a**3,b**3,a*a*b,a*b*b,np.ones_like(a)],1)
NOM=['a','b','a2','b2','ab','a3','b3','a2b','ab2','1']
print('PHI-140: que error sale al estimar el 0,35 y si el residuo senala el termino correcto (1.000 repeticiones)')
for s in (.005,.01,.05):
    for n in (200,1000):
        E=[];ok=0;falsas=0;tarda=[]
        for r in range(1000):
            g=np.random.default_rng([140,r]); a,b=g.uniform(-1,1,(2,n)); y=.6*a+.2*b*b+.35*a*b+s*g.normal(size=n); B=bib(a,b); res=y-.6*a-.2*b*b
            c=np.abs(B.T@res)/np.linalg.norm(B,axis=0); ok+=NOM[int(c.argmax())]=='ab'
            w=np.linalg.lstsq(B[:,[0,3,4]],y,rcond=None)[0]; E.append(w[2]-.35)
            falsas+=(np.abs(s*g.normal(size=400))>5*s).sum(); f=np.flatnonzero(np.abs(res)>5*s); tarda.append(f[0]+1 if len(f) else n+1)
        E=np.array(E); print(f'  ruido {s:<5} n={n:<4} error tipico {E.std():.1e}; tan cerca como 0,349247 o mas: {100*np.mean(abs(E)<=.000753):.0f} %; termino correcto {ok/10:.1f} %; aviso en el paso {np.median(tarda):.0f} (mediana); falsas alarmas {falsas} en 400.000')
# ---------- PHI-146
PAR=[(i,j) for i in range(16) for j in range(i,16)]
def B2(X): return np.concatenate([np.ones((len(X),1)),X]+[np.stack([X[:,i]*X[:,j] for i,j in PAR],1)],1)
VARS=[()]+[(i,) for i in range(16)]+PAR
def vecinos(tipo,g):
    if tipo=='anillo': return [((i-1)%16,(i+1)%16) for i in range(16)]
    if tipo=='cuadricula': return [tuple({(i//4)*4+(i+1)%4,(i//4)*4+(i-1)%4,(i+4)%16,(i-4)%16}) for i in range(16)]
    return [tuple(g.choice([j for j in range(16) if j!=i],3,replace=False)) for i in range(16)]
def ley(V,g):
    W=np.zeros((16,153)); 
    for i,v in enumerate(V):
        W[i,1+i]=g.uniform(.2,.5)
        for j in v:
            if g.random()<.5: W[i,1+j]=g.choice([-1,1])*g.uniform(.1,.3)
            else: W[i,17+PAR.index((min(i,j),max(i,j)))]=g.choice([-1,1])*g.uniform(.1,.3)
    return W
def omp(D,Y,tope=12):
    n=len(D); esc=np.linalg.norm(D,axis=0); Dn=D/esc; S=[];r=Y;mej=(np.inf,None,None)
    for k in range(tope):
        c=np.abs(Dn.T@r); c[S]=0; S.append(int(c.argmax())); w=np.linalg.lstsq(Dn[:,S],Y,rcond=None)[0]; r=Y-Dn[:,S]@w; b=n*np.log(r@r/n+1e-30)+2*np.log(153)*(k+1)+np.log(n)*(k+1)
        if b<mej[0]: mej=(b,list(S),w/esc[S])
    return mej[1],mej[2]
print('PHI-146: 10 redes de cada tipo, ruido 1e-4, 200 pruebas por nodo')
for n in (30,40,60,100):
    tot={};fp=0;fpf=0;daf=0;err=[]
    for t,tipo in enumerate(('anillo','cuadricula','irregular')):
        hay=da=0
        for r in range(10):
            g=np.random.default_rng([146,t,r]); V=vecinos(tipo,g); W=ley(V,g); X=g.uniform(-1,1,(n,16)); D=B2(X); Y=D@W.T+1e-4*g.normal(size=(n,16)); XT=g.uniform(-1,1,(200,16)); DT=B2(XT); YT=DT@W.T+1e-4*g.normal(size=(200,16))
            for i in range(16):
                S,w=omp(D,Y[:,i]); con={j for s in S for j in VARS[s]}-{i}; fuerte={j for s,z in zip(S,w) if abs(z)>.01 for j in VARS[s]}-{i}; fpf+=len(fuerte-set(V[i])); daf+=len(fuerte&set(V[i])); hay+=len(V[i]); da+=len(con&set(V[i])); fp+=len(con-set(V[i])); err.append(np.mean((YT[:,i]-DT[:,S]@w)**2))
        tot[tipo]=(da,hay)
    print(f'  {n:>3} observaciones: '+', '.join(f'{k} {a}/{b}' for k,(a,b) in tot.items())+f'; suma {sum(a for a,_ in tot.values())}/{sum(b for _,b in tot.values())}; falsas {fp}; quitando coeficientes menores de 0,01: {daf} buenas y {fpf} falsas; error {np.sqrt(np.median(err)):.1e} (mediana), {np.sqrt(np.max(err)):.1e} (peor nodo)')

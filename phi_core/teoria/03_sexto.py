"""Experimento: secuencias de universos de 5 tipos con formas distintas. Mide si el parentesco (calculado ANTES de observar) ahorra."""
import sys, math, itertools
import numpy as np
K=3; EPS=.05; CEL=9; PUERTOS=[3,3,3,4,2]; CLAN=[0,0,0,1,1]   # funcion, estado, recurrencia, cuatro mandos, dos mandos
PERM=list(itertools.permutations(range(3))); GIRO=[3*b+a for a in range(3) for b in range(3)]
def orbita(t):
    return np.array(sorted({tuple(p[x] for x in (t[GIRO] if w else t)) for p in PERM for w in (0,1)}))
def genera(tipo,T,par,n,r):
    P=PUERTOS[tipo]; X=r.integers(0,3,(n,P)); y=np.zeros(n,int); a,b=par
    for i in range(n):
        if tipo==1 and i: X[i,0]=y[i-1]
        if tipo==2 and i>1: X[i,0]=y[i-1]; X[i,1]=y[i-2]
        v=T[3*X[i,a]+X[i,b]]; y[i]=v if r.random()>EPS else (v+r.integers(1,3))%3
    return X,y
l1,l0=math.log(1-EPS),math.log(EPS/2)
def lse(a,ax=None):
    m=a.max(axis=ax,keepdims=True); s=m+np.log(np.exp(a-m).sum(axis=ax,keepdims=True)); return float(s.ravel()[0]) if ax is None else np.squeeze(s,ax)
def evid(X,y,bib):
    P=X.shape[1]; pares=list(itertools.combinations(range(P),2)); n=len(y); C=np.zeros((len(pares),9,3))
    for i,(a,b) in enumerate(pares): np.add.at(C[i],(3*X[:,a]+X[:,b],y),1)
    lc=C*l1+(C.sum(2,keepdims=True)-C)*l0; base=(lse(lc,2)-math.log(3)).sum(1); post=np.exp(lc-lc.max(2,keepdims=True)); post/=post.sum(2,keepdims=True)
    pz=[np.array([[lc[i][np.arange(9),t].sum() for t in o] for i in range(len(pares))])-math.log(len(o)*len(pares)) for o in bib]
    return pares,base-math.log(len(pares)),post,pz
def ensaya(ec,bib,w,T,par,Z):
    "mezcla w (w[-1]=base). Devuelve log-evidencia, acierto en Z, posterior por componente y mejor tabla de la base"
    pares,base,post,pz=ec; L=[lse(p)+math.log(max(q,1e-12)) for p,q in zip(pz,w)]+[lse(base)+math.log(max(w[-1],1e-12))]; ev=lse(np.array(L)); G=np.zeros((len(pares),9,3))
    for i in range(len(pares)):
        G[i]+=post[i]*math.exp(base[i]+math.log(max(w[-1],1e-12))-ev)
        for o,p,q in zip(bib,pz,w):
            W=np.exp(p[i]+math.log(max(q,1e-12))-ev)
            for t,x in zip(o,W):
                if x>1e-9: G[i][np.arange(9),t]+=x
    S=sum(G[i][3*Z[:,a]+Z[:,b]] for i,(a,b) in enumerate(pares)); ac=(S.argmax(1)==T[3*Z[:,par[0]]+Z[:,par[1]]]).mean()
    i=int(base.argmax()); return ev/math.log(2),ac,np.exp(np.array(L)-ev),post[i].argmax(1),post[i].max(1).min()*math.exp(base[i]-lse(base))
class Memoria:
    "biblioteca comun; cada metodo solo cambia los pesos previos"
    def __init__(s): s.bib=[]; s.nac=[]; s.h=[]   # h[i] = lista de (tipo, encajo) DESPUES de nacer
    def pesos(s,modo,tipo,q_real=None):
        n=len(s.bib)
        if modo=='nada' or n==0: return np.r_[np.zeros(n),1.]
        if modo=='uniforme': return np.full(n+1,1/(n+1))
        if modo=='mitad': return np.r_[np.full(n,.5/n),.5]
        if modo=='exito': v=np.array([2+sum(e for _,e in h) for h in s.h]+[1.]); return v/v.sum()          # como nucleo.py: solo exitos, nacimiento incluido
        if modo=='oraculo': q=np.array(q_real)
        else:
            tot=[(CLASE(s.nac[i],t,modo),e) for i,h in enumerate(s.h) for t,e in h]
            def tasa(c): v=[e for d,e in tot if d==c]; g=[e for _,e in tot]; g0=(sum(g)+.25)/(len(g)+5.); return (sum(v)+4*g0)/(len(v)+4)     # renacimiento medio entre esos tipos
            q=[]
            for i,h in enumerate(s.h):
                r0=tasa(CLASE(s.nac[i],tipo,modo)); m=[e for t,e in h if modo=='global' or CLASE(s.nac[i],t,modo)==CLASE(s.nac[i],tipo,modo)]; q.append((sum(m)+2*r0)/(len(m)+2))
            q=np.array(q)
        t=q.sum(); q=q*min(1,.95/t) if t>0 else q; return np.r_[q,1-q.sum()]
def CLASE(a,b,modo): return 0 if modo=='global' else (a,b)
MODOS=['nada','exito','uniforme','mitad','global','tipos','oraculo']; CORTES=[4,8,12,20,40]
def secuencia(mundo,sem,largo=24):
    r=np.random.default_rng([3,sem]); fam=[[r.integers(0,3,9) for _ in range(6)] for _ in range(2)]; z=1/np.arange(1,7); z/=z.sum(); M=Memoria(); R=[]
    for u in range(largo):
        tipo=int(r.integers(5)) if u>=5 else [0,1,2,3,4][u]; clan=CLAN[tipo] if mundo=='clanes' else 0; pr={'parientes':.8,'clanes':.8,'raros':.15,'ajenos':0.}[mundo]
        T=fam[clan][r.choice(6,p=z)] if r.random()<pr else r.integers(0,3,9); o=orbita(T); T=o[r.integers(len(o))]; P=PUERTOS[tipo]; par=tuple(int(x) for x in sorted(r.choice(P,2,replace=False)))
        X,y=genera(tipo,T,par,40,r); Z=r.integers(0,3,(200,P)); qr=[]
        for b in M.bib:
            k=[pr*z[j] for j in range(6) if (orbita(fam[clan][j])[0]==b[0]).all()]; qr.append(sum(k)+(1-pr)*len(b)/3**9)
        fila={}; EC=[evid(X[:n],y[:n],M.bib) for n in CORTES]; real=[i for i,b in enumerate(M.bib) if any((b==T).all(1))]
        for m in MODOS:
            w=M.pesos(m,tipo,qr); fila[m]=[ensaya(ec,M.bib,w,T,par,Z)[:2] for ec in EC]; fila['q_'+m]=[(float(w[i]),int(i in real)) for i in range(len(M.bib))]
        w=M.pesos('uniforme',tipo); ev,ac,po,tab,seg=ensaya(EC[-1],M.bib,w,T,par,Z); w0=np.array([len(b)/3**9 for b in M.bib]); fila['techo']=float(sum(q*math.log2(q/p) for q,p in zip(qr,w0) if q>0)+(1-sum(qr))*math.log2((1-sum(qr))/(1-w0.sum()))) if M.bib else 0.; R.append((u,len(M.bib),fila))
        # coste de calculo: puesto de la pieza verdadera en cada orden
        if real: fila['puesto']={m:1+int(sum(M.pesos(m,tipo,qr)[:-1]>M.pesos(m,tipo,qr)[real[0]]+1e-12)+sum(abs(M.pesos(m,tipo,qr)[:-1]-M.pesos(m,tipo,qr)[real[0]])<1e-12)/2-.5) for m in ('exito','uniforme','mitad','global','tipos','oraculo')}
        for i in range(len(M.bib)): M.h[i].append((tipo,float(po[i]>.5)))
        if po[-1]>.5 and seg>.8: M.bib.append(orbita(tab)); M.nac.append(tipo); M.h.append([])
    return R
def auc(v):
    x=np.array([a for a,_ in v]); e=np.array([b for _,b in v]); p,n=x[e==1],x[e==0]
    return float(np.mean((p[:,None]>n)+.5*(np.abs(p[:,None]-n)<1e-12))) if len(p) and len(n) else float('nan')
if __name__=='__main__':
    # uso: corre MUNDO desde hasta largo CARPETA [modos separados por coma]  |   tabla MUNDO largo CARPETA
    import pickle,glob
    if sys.argv[1]=='corre':
        mundo,a,b,lar,car=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; MODOS=sys.argv[7].split(',') if len(sys.argv)>7 else MODOS; ext='_'+MODOS[-1] if len(sys.argv)>7 else ''
        pickle.dump([secuencia(mundo,s,lar) for s in range(a,b)],open(f'{car}/03_{mundo}_{lar}_{a}{ext}.pkl','wb')); sys.exit()
    mundo,lar,car=sys.argv[2],int(sys.argv[3]),sys.argv[4]; D={}
    for f in sorted(glob.glob(f'{car}/03_{mundo}_{lar}_*.pkl')):      # mismas semillas con otros modos: se funden (los mundos son identicos)
        for i,R in enumerate(pickle.load(open(f,'rb'))):
            k=int(f.split(f'_{lar}_')[1].split('.')[0].split('_')[0])+i
            if k in D:
                for x,y in zip(D[k],R): assert x[2]['nada']==y[2]['nada']; x[2].update({a:b for a,b in y[2].items() if a!='puesto'}); x[2].get('puesto',{}).update(y[2].get('puesto',{}))
            else: D[k]=R
    A=list(D.values()); MODOS=[m for m in MODOS if all(m in x[2] for R in A for x in R)]
    for nom,f in (('sexto universo',lambda u:u==5),(f'universos 7 a {lar}',lambda u:u>5)):
        F=[x for R in A for x in R if f(x[0])]; print(f'== {mundo} | {nom} | {len(F)} universos, {len(A)} secuencias, piezas {np.mean([x[1] for x in F]):.1f} | techo teorico medio {np.mean([x[2]["techo"] for x in F]):.2f} bits')
        for m in MODOS:
            dif=lambda ref:np.array([np.mean([x[2][m][-1][0]-x[2][ref][-1][0] for x in R if f(x[0])]) for R in A]); g,d=dif('nada'),dif('uniforme'); ac=np.array([[c[1] for c in x[2][m]] for x in F]).mean(0); pu=[x[2]['puesto'][m] for x in F if 'puesto' in x[2] and m!='nada']; q=[z for x in F for z in x[2]['q_'+m]]
            print(f'{m:9s} ahorro {g.mean():6.2f} +-{g.std()/len(g)**.5:4.2f} | contra uniforme {d.mean():+5.2f} +-{d.std()/len(d)**.5:4.2f} | acierto '+' '.join(f'{n}:{100*v:4.1f}' for n,v in zip(CORTES,ac))+(f' | puesto {np.mean(pu):.2f}' if pu else '')+(f' | AUC {auc(q):.3f} cree {np.mean([a for a,_ in q]):.3f} encaja {np.mean([b for _,b in q]):.3f}' if m!='nada' and q else ''))

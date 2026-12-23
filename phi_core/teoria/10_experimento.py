"""Uso: 10_experimento.py leyes | tabla | roto | crece | aprendiz
Cambio ~ N(-d,1); observacion = suma de los cambios puestos + ruido s. techo(d,s,K) es el teorema 1."""
import numpy as np, sys, math, os, importlib.util
from scipy.stats import norm
sp=importlib.util.spec_from_file_location('q',os.path.join(os.path.dirname(os.path.abspath(__file__)),'10_enchufe.py')); Q=importlib.util.module_from_spec(sp); sp.loader.exec_module(Q)
psi=lambda x: norm.pdf(x)-x*norm.sf(x)
kap=lambda s,K: K/(K+s*s)
techo=lambda d,s,K: K/2*(math.sqrt(kap(s,K)/K+d*d)-d)
def fijo(d,s,K): x=max(d,.6120); return kap(s,K)*x*psi(x)/d     # techo de cualquier plan NO adaptativo
def uno_adapta(d,s): # de uno en uno con abandono y aceptacion optimos (programacion dinamica)
    g=np.linspace(-6,6,1201); n=min(400,int(20*s*s)+4); z=np.linspace(-4.5,4.5,61); w=norm.pdf(z); w/=w.sum(); lo,hi=0,1.; v=[1/(1+t/s**2) for t in range(n+1)]
    for _ in range(16):
        lam=(lo+hi)/2; J=np.maximum(g,0)
        for t in range(n-1,0,-1): J=np.maximum(np.maximum(g,0),-lam+sum(q*np.interp(g+x*math.sqrt(v[t]-v[t+1]),g,J) for x,q in zip(z,w)))
        if sum(q*np.interp(-d+x*math.sqrt(1-v[1]),g,J) for x,q in zip(z,w))>lam: lo=lam
        else: hi=lam
    return lo
MS=(1,2,3,4,6,8,12,16,24,32,48,64,96,128,256,512)
def lote(d,s,K): return max((k/math.sqrt(k+s*s/m)*psi(d*math.sqrt(k+s*s/m))/m,k,m) for k in range(1,K+1) for m in MS)
def ingenua(d,s): t=math.sqrt(1+s*s); return norm.pdf(d/t)/t-d*norm.sf(d/t)
def criba(d,s,K,m,reps,sem,x=None,creo=None):
    G=[]; cd,cg,cs=creo or (d,1.,s)
    for i in range(reps):
        r=np.random.default_rng([10,sem,i]); X=r.normal(-d,1,m*K) if x is None else x(r,m*K); c=Q.Criba(m*K,m,cd,cg,cs,K,semilla=1000*sem+i)
        for _ in range(m): S=c.elige(); c.anota(S,X[S].sum()+s*r.normal())
        G.append(X[c.queda()].sum()/m)
    return np.mean(G),np.std(G)/math.sqrt(reps)
def leyes():
    x=np.linspace(.01,4,40000); v=x*psi(x); i=v.argmax(); print(f'max x*psi(x)={v[i]:.4f} en x={x[i]:.4f}; se acepta {norm.sf(x[i]):.4f}')
    for d in (.05,.1,.2,.5,1.):
        lo,hi=1,1e6
        for _ in range(200):
            t=math.sqrt(lo*hi)
            if norm.pdf(d/t)/norm.sf(d/t)>d*t: lo=t
            else: hi=t
        print(f'dano {d}: la maquina ingenua EMPEORA si el ruido por prueba pasa de {math.sqrt(lo*lo-1):.2f}; comprobacion {ingenua(d,.99*math.sqrt(lo*lo-1)):+.5f} {ingenua(d,1.01*math.sqrt(lo*lo-1)):+.5f}')
def tabla():
    print(' d    s    K | uno optimo | lote (k,m)     | techo no adapt | criba          | TECHO  criba/TECHO | ingenua')
    a=int(sys.argv[2]) if len(sys.argv)>2 else 0
    for d,s,K,reps in ((.5,1,8,100),(.5,3,30,100),(.2,1,30,100),(.2,3,8,100),(.2,3,30,100),(.2,3,200,16),(.1,3,200,16),(1.,3,30,100))[a:]:
        o=uno_adapta(d,s); l=lote(d,s,K); c=criba(d,s,K,60,reps,1); t=techo(d,s,K)
        print(f'{d:3} {s:3} {K:4} | {o:9.4f}  | {l[0]:.4f} ({l[1]},{l[2]}) | {fijo(d,s,K):9.4f}      | {c[0]:.4f}+-{c[1]:.4f} | {t:.4f}  {c[0]/t:.2f} | {ingenua(d,s):+.4f}',flush=True)
def roto():
    d,s,K=.2,3,30
    if sys.argv[2:]: return parejas(d,s,K)
    print('caso base d=.2 s=3 K=30; uno optimo',round(uno_adapta(d,s),4))
    for nom,creo in (('bien calibrada',None),('cree dano x2',(.4,1,3)),('cree dano /2',(.1,1,3)),('cree ruido x2',(.2,1,6)),('cree ruido /3',(.2,1,1)),('cree sigma x2',(.2,2,3)),('cree sigma /2',(.2,.5,3))): print(f'  {nom:16}',*[round(float(z),3) for z in criba(d,s,K,60,60,2,creo=creo)])
    x=lambda r,n: np.where(r.random(n)<.04,4.9,-.4125)   # 4% muy buenos, 96% algo malos: media -.2, desviacion 1.04
    print('  no gaussiana 4%  ',*[round(float(z),3) for z in criba(d,s,K,60,60,2,x=x)])
def parejas(d,s,K):
    print('interaccion j por pareja (desv.) | uno a uno (mejor m) | criba | aceptados criba')
    for j in (0,.02,.05,.1,.2):
        A=[];B=[];N=[]
        for i in range(12):
            r=np.random.default_rng([10,5,i]); n=900; X=r.normal(-d,1,n); J=np.triu(r.normal(0,j,(n,n)),1); val=lambda S: X[S].sum()+J[np.ix_(S,S)].sum()
            c=Q.Criba(n,30,d,1,math.sqrt(9+j*j*435),K,semilla=i)
            for _ in range(30): S=np.sort(c.elige()); c.anota(S,val(S)+s*r.normal())
            q=c.queda(); A.append(val(q)/30); N.append(len(q)); H=[]
            for m in (2,4,8):
                a=[]; v=0.
                for k in range(30//m):
                    w=val(np.array(a+[k])); y=w-v+s*r.normal()/math.sqrt(m)
                    if (y*m/9-d)>0: a.append(k); v=w
                H.append(v/30)
            B.append(H)
        print(f'  {j:4} | {np.mean(B,0).max():.3f} | {np.mean(A):.3f}+-{np.std(A)/12**.5:.3f} | {np.mean(N):.0f}',flush=True)
def crece():
    ts=[float(sys.argv[2])] if sys.argv[2:] else (-1,0,.5,1,2)
    print('dano medio d=.5*(q/20)^-t; s=3, K=30; 20 rondas de 20 observaciones. q medio cada 5 rondas (8 vidas) | techo del teorema 3')
    for t in ts:
        q=np.full(8,20.); o=[]; z=20.; Z=[]
        for i in range(20):
            for a in range(8):
                d=.5*(max(q[a],1)/20)**-t; q[a]+=20*criba(d,3,30,20,1,100+20*i+a)[0]
            for _ in range(200): z+=.1*techo(.5*(z/20)**-t,3,30)
            if i%5==4: o.append(round(q.mean(),0)); Z.append(round(z,0))
        print(f'  t={t:4}: {o} | {Z}',flush=True)
# ---- una maquina que aprende de verdad y donde los cambios NO suman: regresion con piezas; pieza util ayuda, inutil sobreajusta
P,UT,NT=600,30,60
def mejora(S,r,util):  # un universo nuevo: pesos nuevos en las piezas utiles; nota = -log error; diferencia con y sin las piezas
    w=np.zeros(P); w[util]=r.normal(0,1,UT); X=r.normal(size=(NT,P)); y=X@w+.5*r.normal(size=NT)
    def e(S):
        if len(S)==0: return -math.log(w@w+.25)
        A=X[:,S]; h=np.zeros(P); h[S]=np.linalg.solve(A.T@A+np.eye(len(S))*4,A.T@y); return -math.log(((h-w)**2).sum()+.25)
    return e
def aprendiz():
    def vida(met,a,sem,m=150):
        r=np.random.default_rng([10,77,sem]); util=r.choice(P,UT,replace=False); est=[]
        if met=='criba':
            K,d,sg,s=a; c=Q.Criba(P,m,d,sg,s,K,semilla=sem)
            for _ in range(m):
                S=c.elige()
                if len(S)==0: break
                e=mejora(S,r,util); c.anota(S,e(S)-e([]))
            est=list(c.queda())
        else:
            k,mm,u=a; p=r.permutation(P); i=0
            for _ in range(m//mm):
                b=list(p[i:i+k]); i+=k; D=[]
                if not b: break
                for _ in range(mm): e=mejora(b,r,util); D.append(e(est+b)-e(est))
                if np.mean(D)>u: est+=b
        g=[]
        for _ in range(40): e=mejora(est,r,util); g.append(e(np.array(est,int))-e([]))
        return np.mean(g),len(est),len(set(est)&set(util))
    import time; t0=time.time(); parte=int(sys.argv[2]) if sys.argv[2:] else None
    G={'uno/lote':[(k,mm,u) for k in (1,2,4,8) for mm in (1,2,4) for u in (0,.01,.02)],'criba':[(K,d,sg,s) for K in (8,2,4) for d in (.003,.01) for sg in (.01,.02) for s in ((.05,.1) if K==8 else (.01,.03))]}
    for met,L in G.items():
        if parte==0 and met=='criba' or parte in (1,2) and met!='criba': continue
        if parte==1: L=L[:8]
        if parte==2: L=L[8:]
        T=[(np.mean([vida(met,a,s)[0] for s in range(3)]),a) for a in L]; b=max(T); print('  ajuste',b,round(time.time()-t0),flush=True); b=b[1]; R=np.array([vida(met,b,s) for s in range(100,112)])
        print(f'  {met:9} ajuste {b}: mejora en universos nuevos {R[:,0].mean():.3f}+-{R[:,0].std()/12**.5:.3f}, piezas {R[:,1].mean():.1f}, utiles {R[:,2].mean():.1f} de {UT}',flush=True)
if __name__=='__main__': globals()[sys.argv[1]]()

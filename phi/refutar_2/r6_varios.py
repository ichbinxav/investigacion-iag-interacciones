"""Refutacion 6: varias comprobaciones cortas. Codigo propio. uso: r6_varios.py cuentas | politicas | pow | preguntas5"""
import numpy as np, sys, time, random, itertools, math
np.seterr(all="ignore")
from scipy.stats import beta, binom, fisher_exact, norm
q=sys.argv[1]
if q=="cuentas":
    print("0/400: cota unilateral 95 %",1-.05**(1/400)," bilateral",1-.025**(1/400)," -> alarma cada",1/(1-.05**(1/400)),"pasos")
    print("30/30 unilateral",.05**(1/30),"bilateral",.025**(1/30)," 19/30:",beta.ppf(.025,19,12),beta.ppf(.975,20,11))
    print("14/36 y 12/36 Fisher p",fisher_exact([[14,22],[12,24]])[1])
    # Henon y campo
    g=np.random.default_rng(3); E=[]
    for _ in range(200):
        while True:
            x=list(g.uniform(-.3,.3,2)); [x.append(1-1.4*x[-1]**2+.3*x[-2]) for _ in range(220)]
            if max(map(abs,x))<3: break
        x=np.array(x[100:]); f=lambda a,b: np.stack([np.ones_like(a),a,b,a*a,a*b,b*b],1); w=np.linalg.lstsq(f(x[1:51],x[:50]),x[2:52],rcond=None)[0]; E.append(np.sqrt(np.mean((f(x[52:-1],x[51:-2])@w-x[53:])**2)))
    print("Henon 50 transiciones sin ruido: RMSE mediano",np.median(E),"(documento 6,31e-16)")
    F=lambda u:.78*u+.15*(np.roll(u,1)+np.roll(u,-1))-.08*u*u
    for nom,gen in (("inicial en [0, 1,5] (como el revisor)",lambda:g.uniform(0,1.5,32)),("inicial normal de media cero",lambda:g.normal(size=32)),("inicial en [-0,5 1,5]",lambda:g.uniform(-.5,1.5,32))):
        uno=div=0
        for _ in range(500):
            u=gen()
            for t in range(1000):
                u=F(u)
                if np.abs(u).max()>1e6: div+=1; break
            else: uno+=np.abs(u-1).max()<1e-3
        print(f"campo, {nom}: acaba en 1 el {uno/5:.0f} %, se dispara el {div/5:.0f} %")
    # deteccion: salto enorme
    print("PHI-79/81 amortizacion:",1528267/(369695-322093),"bloques; coste por criterio y tarea",1528267/64000,"frente a LRU",369695/16000)
    print("PHI-74/76: 97.977/78.408",97977/78408-1,"86.289/97.977",86289/97977-1,"ms 133,97/122,18",133.97/122.18-1)
if q=="politicas":
    m=16; g=np.random.default_rng(0); N=4000; x,y=g.integers(0,m,(2,N)); d=g.normal(size=N); X,Y,D=x.tolist(),y.tolist(),d.tolist()
    def ex(): return [sum(v for i,j,v in zip(X,Y,D) if i>=a and j>=b) for a in range(m) for b in range(m)]
    def su():
        S=[[0.]*(m+1) for _ in range(m+1)]
        for i,j,v in zip(X,Y,D): S[i][j]+=v
        for i in range(m-1,-1,-1):
            for j in range(m-1,-1,-1): S[i][j]+=S[i+1][j]+S[i][j+1]-S[i+1][j+1]
        return [S[i][j] for i in range(m) for j in range(m)]
    A=(x[None]>=np.repeat(np.arange(m),m)[:,None])&(y[None]>=np.tile(np.arange(m),m)[:,None])
    def ne(): return ((x[None]>=np.repeat(np.arange(m),m)[:,None])&(y[None]>=np.tile(np.arange(m),m)[:,None]))@d
    def ns(): return np.bincount(x*m+y,d,m*m).reshape(m,m)[::-1,::-1].cumsum(0).cumsum(1)[::-1,::-1].ravel()
    T={f.__name__:[] for f in (ex,su,ne,ns)}; r=np.array(ex())
    for k in range(9):
        for f in random.Random(k).sample([ex,su,ne,ns],4):
            t=time.perf_counter(); o=f(); T[f.__name__].append(time.perf_counter()-t); assert np.allclose(o,r)
    M={k:np.median(v)*1e3 for k,v in T.items()}; print({k:round(v,3) for k,v in M.items()},"veces: Python",round(M["ex"]/M["su"]),"numpy",round(M["ne"]/M["ns"]),"| documento 265/0,661 =",round(265/.661))
if q=="pow":
    # exponentes <2^64: binario, base 4, deslizante 4, y pow
    R=random.Random(2); n=20000; E=[R.getrandbits(64) for _ in range(n)]
    bi=np.mean([e.bit_length()+bin(e).count("1")-2 for e in E if e])
    def b4(e):
        D=[]; 
        while e: D.append(e&3); e>>=2
        return 2+2*(len(D)-1)+sum(x>0 for x in D[:-1])          # tabla b^2,b^3
    def des(e,w):
        s=bin(e)[2:]; n=1+(1<<(w-1))-1; i=0; pr=True
        while i<len(s):
            if s[i]=="0": n+=1; i+=1; continue
            j=min(i+w,len(s))
            while s[j-1]=="0": j-=1
            n+= 0 if pr else j-i+1; pr=False; i=j
        return n
    print("productos por exponente: binario",round(bi,2),"base 4",round(np.mean([b4(e) for e in E if e]),2),"deslizante 3/4",round(np.mean([des(e,3) for e in E if e]),2),round(np.mean([des(e,4) for e in E if e]),2),"| documento 93,03 y 86,42")
if q=="preguntas5":
    # PHI-124: ¿empata el azar con el voraz siempre? 761 hipotesis, 5 respuestas; solo una parte de las preguntas separa bien, el resto solo aparta a unas pocas
    g=np.random.default_rng(6)
    def arbol(T,pol):
        n=np.zeros(len(T),int); P=[(np.arange(len(T)),0)]
        while P:
            v,d=P.pop()
            if len(v)==1: n[v]=d; continue
            C=np.stack([(T[v]==r).sum(0) for r in range(5)]); s=len(v)**2-(C**2).sum(0); u=np.flatnonzero(s); k=int(np.argmax(s)) if pol=="voraz" else int(g.choice(u))
            for r in range(5):
                w=v[T[v,k]==r]
                if len(w): P.append((w,d+1))
        return n
    for frac in (1.,.3,.1,.03):
        while True:
            nq=300; T=np.zeros((761,nq),int); b=int(round(nq*frac))
            T[:,:b]=g.integers(0,5,(761,b))
            for k in range(b,nq): T[g.choice(761,8,replace=False),k]=g.integers(1,5,8)
            if len(np.unique(T,axis=0))==761: break
        vo=arbol(T,"voraz"); az=np.array([arbol(T,"azar") for _ in range(5)]); print(f"  preguntas buenas {100*frac:.0f} %: voraz {vo.mean():.2f} (max {vo.max()}), azar util {az.mean():.2f} (max {az.max()})",flush=True)

"""Comprueba en pequeno los teoremas 1, 2, 4 y 5 de 23.md. Uso: python 23_exhaustivo.py"""
import itertools, math, os, random, importlib.util
s=importlib.util.spec_from_file_location('e',os.path.join(os.path.dirname(os.path.abspath(__file__)),'23_enchufe.py')); e=importlib.util.module_from_spec(s); s.loader.exec_module(e)
I=None
def teo1(K):
    "todos los ordenes totales de 2 universos, costes 2^0..2^K o fallo, invariantes a cambiar la unidad de cada universo"
    P=[(a,b) for a in [*range(K+1),I] for b in [*range(K+1),I]]; pat=lambda x:(x[0] is not I,x[1] is not I)
    dentro={'pesos '+str(w):(lambda d,w=w:w[0]*d[0]+w[1]*d[1]) for w in ((1,1),(1,2),(2,1),(1,K+1),(K+1,1))}   # (1,K+1) equivale en la rejilla a diccionario
    sg=lambda v:(v>0)-(v<0); res={}
    def valida(R,Q):
        for x in Q:
            for y in Q:
                if x!=y and all(j is I or (i is not I and i<=j) for i,j in zip(x,y)) and R(x,y)!=1: return False
        M={(x,y):R(x,y) for x in Q for y in Q}
        return all(not(M[x,y]>=0 and M[y,z]>=0) or (M[x,z]>=0 and (M[x,z]>0 or (M[x,y]==0 and M[y,z]==0))) for x in Q for y in Q for z in Q)
    for nom,f in dentro.items():
        def base(x,y):
            if pat(x)==pat(y): return sg(f(((y[0]-x[0]) if x[0] is not I else 0,(y[1]-x[1]) if x[1] is not I else 0)))
            return None
        parc=[]
        for i in (0,1):                                         # solo resuelve i  frente a  resuelve los dos: depende del cociente en i
            so=(i==0,i==1); Q=[x for x in P if pat(x) in (so,(True,True))]; ok=[]
            for t in itertools.product((1,0,-1),repeat=2*K+1):
                def R(x,y,t=t):
                    b=base(x,y)
                    if b is not None: return b
                    return t[y[i]-x[i]+K] if pat(x)==so else -t[x[i]-y[i]+K]
                if valida(R,Q): ok.append(t)
            parc.append(ok)
        n=0; emp=0; const=True
        for t0 in parc[0]:
            for t1 in parc[1]:
                for q in (1,0,-1):
                    def R(x,y):
                        b=base(x,y)
                        if b is not None: return b
                        a,c=pat(x),pat(y)
                        if a==(False,False): return -1
                        if c==(False,False): return 1
                        if a==(True,True): return -R(y,x)
                        if c==(True,True): i=0 if a[0] else 1; return (t0,t1)[i][y[i]-x[i]+K]
                        return q if a[0] else -q
                    if valida(R,P): n+=1; emp+=q==0; const&=set(t0)=={-1} and set(t1)=={-1}
        res[nom]=(n,emp,const)
    return res
def teo2(n=20000):
    "la velocidad c^-p no cambia de orden al cambiar la unidad comun; el area log(min(c,B)) si"
    r=random.Random(1); mv=ml=0
    for _ in range(n):
        x=[r.choice([None,*range(1,101)]) for _ in range(4)]; y=[r.choice([None,*range(1,101)]) for _ in range(4)]; k=r.choice([2,5,10])
        v=lambda z,q:sum((c*q)**-1. for c in z if c); g=lambda z,q:-sum(math.log(min(c*q,100)) if c else math.log(100) for c in z)
        a,b=v(x,1)-v(y,1),v(x,k)-v(y,k); mv+=abs(a)>1e-12 and a*b<0; a,b=g(x,1)-g(y,1),g(x,k)-g(y,k); ml+=a*b<-1e-12
    return n,mv,ml
def teo45():
    "todas las parejas de curvas de 3 universos; todo futuro posible de lo no resuelto; exponentes y pesos crecientes"
    B=4; V=[1,2,3,4,None]; F=[5,8,64,None]; PS=[.1,.2,.4,.7,1,1.4,2]; W=[(0,0,1),(0,1,1),(1,1,1),(1,2,5),(1,1,9)]; dec=mal=tot=cambia=0
    fut=lambda X:itertools.product(*[[c] if c else F for c in X])
    v=lambda X,p,w:sum(a*c**-p for a,c in zip(w,X) if c); lg=lambda X,b:sum(math.log(min(c or b,b)) for c in X)
    for X in itertools.product(V,repeat=3):
        FX=list(fut(X))
        for Y in itertools.product(V,repeat=3):
            tot+=1; FY=list(fut(Y)); d=lg(Y,B)-lg(X,B)
            if d>1e-12: cambia+=any(lg(y,b)-lg(x,b)<-1e-12 for x in FX for y in FY for b in (64,))
            if e.gana(X,Y,B): dec+=1; mal+=any(v(x,p,w)<v(y,p,w)-1e-12 for p in PS for w in W for x in FX for y in FY)
    return tot,dec,mal,cambia
if __name__=='__main__':
    for K in (1,2): print('T1 K=%d'%K,{k:'validos %d, con empate entre conjuntos %d, manda siempre resolver mas: %s'%v for k,v in teo1(K).items()})
    print('T2 parejas %d; velocidad cambia %d; area log cambia %d'%teo2()); print('T4-5 parejas %d; certificadas %d; certificadas y falsas %d; el area log con tope decide y luego cambia %d'%teo45())

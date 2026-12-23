# (1) cota superior certificada de la densidad con azar por ventana (adversario adaptativo); (2) comprobaciones del Teorema B; (3) media de bits iid
import sys,time,itertools,math,random
from math import comb
t0=time.time(); el=lambda:time.time()-t0
def trans(w,k,eps):
    """estado: tupla de w-1 (x,leido,T). devuelve lista por estado y bit: (coste,[(prob,estado)])"""
    m=w-k+1; memo={}
    def lect(x,le):   # distribucion de conjuntos leidos
        def rec(le,azar):
            o=sum(1 for i in range(w) if le[i] and x[i]); z=sum(le)-o
            if o>=k or z>=m: return {le:1.}
            U=[i for i in range(w) if not le[i]]; ops=U if azar else [U[-1]]
            r={}
            for i in ops:
                l=le[:i]+(1,)+le[i+1:]
                for a,p in sub(l,azar).items(): r[a]=r.get(a,0)+p/len(ops)
            return r
        c={}
        def sub(l,azar):
            if (l,azar) not in c: c[l,azar]=rec(l,azar)
            return c[l,azar]
        r={}
        for az,pe in ((True,eps),(False,1-eps)):
            if pe:
                for a,p in sub(le,az).items(): r[a]=r.get(a,0)+pe*p
        return r
    def paso(e,b):
        x=tuple(t[0] for t in e)+(b,); le=tuple(t[1] for t in e)+(0,); T=[t[2] for t in e]+[0]
        u=sum(x); g,need=(1,k) if u>=k else (0,m); h=sum(1 for i in range(w) if T[i] and x[i]==g); ad=0
        for i in range(w-1,-1,-1):
            if h>=need: break
            if x[i]==g and not T[i]: T[i]=1;h+=1;ad+=1
        r={};c=-ad
        for l,p in lect(x,le).items():
            c+=p*(sum(l)-sum(le)); s=tuple(zip(x,l,T))[1:]; r[s]=r.get(s,0)+p
        return c,r
    ini=[tuple((b,0,0) for b in y) for y in itertools.product((0,1),repeat=w-1)]
    idx={};L=[];pend=list(ini)
    for s in ini: idx[s]=len(idx)
    j=0;orden=list(ini)
    while j<len(orden):
        s=orden[j];j+=1;f=[]
        for b in (0,1):
            c,r=paso(s,b);lst=[]
            for t,p in r.items():
                if t not in idx: idx[t]=len(idx);orden.append(t)
                lst.append((p,idx[t]))
            f.append((c,lst))
        L.append(f)
    return L
def dens(L,P,it=3):
    """T^P monotono y aditivo: densidad <= max(T^P V - V)/P para cualquier V; vale en cada vuelta"""
    V=[0.]*len(L);best=9
    for _ in range(it):
        N=V
        for _ in range(P): N=[max(c+sum(p*N[t] for p,t in l) for c,l in f) for f in L]
        best=min(best,max(a-b for a,b in zip(N,V))/P); V=N
    return best
def regla(x,w,k,j0=0):
    """regla de la derecha desde cero sobre x; devuelve leidos"""
    m=w-k+1;R=set()
    for s in range(len(x)-w+1):
        o=sum(x[i] for i in range(s,s+w) if i in R); z=sum(1 for i in range(s,s+w) if i in R)-o
        for i in range(s+w-1,s-1,-1):
            if o>=k or z>=m: break
            if i not in R: R.add(i);o+=x[i];z+=1-x[i]
    return len(R)
def certT(x,w,k):
    m=w-k+1;T=set();n1=n0=0
    for s in range(len(x)-w+1):
        g,need=(1,k) if sum(x[s:s+w])>=k else (0,m)
        h=sum(1 for i in range(s,s+w) if i in T and x[i]==g)
        for i in range(s+w-1,s-1,-1):
            if h>=need:break
            if x[i]==g and i not in T:T.add(i);h+=1;n1+=g;n0+=1-g
    return n1,n0
def B(x,w,k,S):
    """adivina que las posiciones con resto en S sobran; si falla, regla de la derecha desde esa ventana (sin reutilizar)"""
    m=w-k+1;R=set()
    for s in range(len(x)-w+1):
        for i in range(s,s+w):
            if i%(w+1) not in S: R.add(i)
        o=sum(x[i] for i in range(s,s+w) if i in R); z=sum(1 for i in range(s,s+w) if i in R)-o
        if o<k and z<m: return len(R)+regla(x[s:],w,k),False
    return len(R),True
if __name__=="__main__":
    q=sys.argv[1]
    if q=="dens":
        for w,k in ((3,2),(4,2),(5,2),(5,3),(6,2),(6,3)):
            d=w-k; inf=max(d*a/((a+1)*(w+a)) for a in range(1,k+1))
            for eps in (0,.2,.4,.6,.8,1):
                if el()>45: sys.exit("corte")
                L=trans(w,k,eps); v=dens(L,20*(w+1) if len(L)<1500 else 5*(w+1))
                print(f"w{w} k{k} eps{eps} estados{len(L)} sup {v:.5f} det {d/(w+1):.5f} inf {inf:.5f} coc_sup {v*(w+1)/d:.4f} coc_inf {inf*(w+1)/d:.4f} t{el():.0f}",flush=True)
    if q=="comp":
        random.seed(1); peor=-9;okp=0;fallos=0
        for w,k in ((3,2),(4,2),(5,2),(5,3),(6,3)):
            d=w-k; l=w*(w+1)
            pats=list(itertools.combinations(range(w+1),d))
            for t in range(60):
                tipo=t%2
                if tipo: P=random.choice(pats); x=[0 if i%(w+1) in P else 1 for i in range(l)]; 
                else: P=None; x=[random.random()<random.choice((.3,.5,.7)) and 1 or 0 for i in range(l)]
                C=sum(certT(x,w,k))
                for S in pats:
                    r,ok=B(x,w,k,S); e=r-C
                    peor=max(peor,(e-d*l/(w+1))/w)
                    if ok and e>d: fallos+=1      # mu=1: exceso <= d
                    if S==P: okp+=ok; fallos+=(not ok)
        print("peor perdida / w (cota 3):",round(peor,3),"aciertos",okp,"fallos",fallos,"t",round(el()),flush=True)
        # Teorema A: enumera dos bloques; ventanas <=d ceros y todos los unos necesarios
        mal=0;nn=0
        for w in range(3,9):
            for k in range(2,(w+1)//2+1):
                d=w-k
                for a in range(1,k+1):
                    for u in itertools.combinations(range(d+a),a):
                        for v in itertools.combinations(range(d+a),a):
                            b=lambda c:[1 if i in c else 0 for i in range(d+a)]
                            x=b(u)+[1]*k+b(v)+[1]*(k-a); nn+=1
                            if any(sum(x[s:s+w])<k for s in range(len(x)-w+1)) or sum(x[:w])!=k or sum(x[-w:])!=k: mal+=1
            print("Teorema A hasta w",w,"cadenas",nn,"malas",mal,"t",round(el()),flush=True)
    if q=="media":
        random.seed(7)
        for w,k,p in ((5,3,.5),(9,5,.5),(17,9,.5),(33,17,.5),(33,11,.5),(33,17,.7),(33,11,.45)):
            if el()>45: sys.exit("corte")
            n=20000 if w<20 else 12000; x=[int(random.random()<p) for _ in range(n)]
            Q=regla(x,w,k);c1,c0=certT(x,w,k); m=w-k+1
            # tau exacto de una ventana
            et=0
            for a in range(k):
                for b in range(m): et+=comb(a+b,a)*p**a*(1-p)**b
            low=max(c1/p,c0/(1-p),n/w*et)
            print(f"w{w} k{k} p{p} lect/n {Q/n:.4f} C/n {(c1+c0)/n:.4f} exceso/n {(Q-c1-c0)/n:.4f} peor_det {(max(k,m)-1)/(w+1):.4f} cota_inf_lect/n {low/n:.4f} t{el():.0f}",flush=True)

# Comprueba con enteros y fracciones las cotas mejoradas de XLIV para 128 posiciones, ancho 16. Uso: python3 verifica_cotas.py [inferior|superior|ensayo]
# INFERIOR. 16 bloques de 7 posiciones, cada uno seguido de un uno: 16*(7+1)=128. Cada bloque se sortea con los pesos de inferior_k7.json.
#   Coste limpio >= d*C + exceso; el exceso no crece con d, asi que vale el de d grande para todo f. R* >= 1 + (min_arbol E[exceso]/E[C+1])/d.
# SUPERIOR. Arboles de prefijos de XLIV, pero la mezcla depende del simbolo anterior s, y se descuentan negativas reutilizables.
#   Si E_s[extra(j,k)] + phi(s,j) - phi(j,k) <= lam*c(j) para todo s,j,k, phi(16,.)>=0 y phi(.,16)<=0, entonces R* <= 1+lam/d.
import json,os,sys,random
from fractions import Fraction as F
from functools import lru_cache
A=os.path.dirname(os.path.abspath(__file__))+'/'
def cert(x,k):return bin(x).count('1')+sum(not(x>>i&1) and (i==0 or x>>(i-1)&1) for i in range(k))
def inferior():
    o=json.load(open(A+'inferior_k7.json'));k=o['k'];P=[(int(s[::-1],2),w) for s,w in o['pesos'].items()];n=len(P)
    I=[(i,j) for i in range(k) for j in range(i+1,k+1)];m=[(1<<j)-(1<<i) for i,j in I]
    cero=[sum(1<<a for a,(x,_) in enumerate(P) if not x&q) for q in m]
    mal=[{a:w for a,(x,w) in enumerate(P) if bin(x&q).count('1')>1} for q in m]   # positiva que no aisla: exceso 1
    def hoja(x,N):       # negativas que no sirven: en cada racha, numero menos minimo cubrimiento de un punto
        e=0;i=0
        while i<k:
            if x>>i&1:i+=1;continue
            j=i
            while j<k and not x>>j&1:j+=1
            H=[I[q] for q in N if I[q][0]>=i and I[q][1]<=j];e+=len(H)-min(sum(a<=p<b for a,b in H) for p in range(i,j));i=j
        return e
    @lru_cache(None)
    def v(S,N):
        if S&(S-1)==0:a=S.bit_length()-1;return P[a][1]*hoja(P[a][0],N)
        r=None
        for q in range(len(m)):
            z=S&cero[q]
            if z and z!=S:
                p=S^z;t=sum(w for a,w in mal[q].items() if p>>a&1)
                if r is not None and t>=r:continue
                t+=v(p,N)
                if r is not None and t>=r:continue
                t+=v(z,tuple(sorted(N+(q,))));r=t if r is None else min(r,t)
        return r
    num=v((1<<n)-1,());den=sum(w*(cert(x,k)+1) for x,w in P);a=F(num,den)
    print('inferior: soporte',n,'estados',v.cache_info().currsize,'A >=',a,float(a));return a
def extra(j,k,p,d):
    e=len(p)-(j>0)
    if j<16:return e-min(d,sum(j<a<=j+1+k for a in p))
    return e-(min(d-1,sum(k<=a<16 for a in p)) if 1<=k<16 else 0)
def camino(t,j):
    p=[]
    while type(t)!=int:a,l,r=t;p.append(a);t=l if j<a else r
    assert t==j;return p
def carga(d):
    o=json.load(open(A+f'superior_d{d}.json'));g={s:i for i,e in enumerate(o['grupos']) for s in e}
    return o,g,[[F(v) for v in a] for a in o['phi']],[[(F(p),t) for p,t in a] for a in o['mezclas']]
def superior(d):
    o,g,phi,M=carga(d);assert o['d']==d and sorted(g)==list(range(17))
    assert min(phi[g[16]])>=0 and max(a[16] for a in phi)<=0
    lam=F(-9)
    for i,mz in enumerate(M):
        assert sum(p for p,_ in mz)==1 and min(p for p,_ in mz)>0
        for j in range(17):
            C=[(p,camino(t,j)) for p,t in mz]
            for k in range(17):
                E=sum(p*extra(j,k,c,d) for p,c in C)
                lam=max(lam,(E+phi[i][j]-phi[g[j]][k])/(1+(0<j<16)))
    print('superior d',d,'lam <=',float(lam),'R* <=',float(1+lam/d));return lam
def ensayo(d,N,semilla=17):   # en cada ejecucion: coste real (historia + terminacion optima de XLIV) <= d*C + suma de extras; y reconstruccion con fallos
    o,g,phi,M=carga(d);R=random.Random(semilla);peor=0;hechos=0;holg=0
    M=[([float(p) for p,_ in a],[t for _,t in a]) for a in M]
    ent=[[0]*128,[1]*128]+[[int(i%q==r) for i in range(128)] for q in (2,3,5,9,16,17,18,20,33) for r in (0,q-1)]
    ent+=[[int(R.random()<p) for _ in range(128)] for p in [.01,.03,.06,.1,.2,.5,.9] for _ in range(N)]
    for x in ent:
        x=x[:R.choice([128,128,127,100,37])];n=len(x)
        C=sum(x)+sum(-(-len(r)//16) for r in ''.join(map(str,x)).split('1') if r);tot=0;reps=6
        for _ in range(reps):
            H=[];pos=0;s=16;pasos=[]
            while pos<n:
                pr,ts=M[g[s]];t=R.choices(ts,pr)[0];p=[]
                while type(t)!=int:
                    a,l,r=t;b=min(pos+a,n);z=any(x[pos:b]);H.append((pos,b,z));p.append(a);t=l if z else r
                pasos.append((t,p));s=t;pos+=16 if t==16 else t+1
            ex=sum(extra(j,(pasos[i+1][0] if i+1<len(pasos) else 16),p,d) for i,(j,p) in enumerate(pasos))
            c=[0]*n
            for a,b,z in H:
                if not z:
                    for i in range(a,b):c[i]+=1
                elif sum(x[a:b])==1:c[x.index(1,a,b)]+=1
            L=0;E=[0]
            for i in range(n):
                if x[i]:L+=E[-1]+max(0,d-c[i]);E=[0]
                else:E.append(max(E[-1],E[max(0,len(E)-16)]+max(0,d-c[i])))
            L+=E[-1];real=len(H)+L;assert real<=d*C+ex,(x,real,d*C,ex);holg+=d*C+ex-real;tot+=real;hechos+=1
        peor=max(peor,tot/reps/(d*C))
    print('ensayo d',d,'ejecuciones',hechos,'desigualdad por camino siempre cierta; holgura media',round(holg/hechos,2),'mayor cociente medio visto',round(peor,4))
if __name__=='__main__':
    q=sys.argv[1] if len(sys.argv)>1 else 'todo'
    if q in('todo','superior'):[superior(d) for d in(2,3)]
    if q in('todo','ensayo'):[ensayo(d,12) for d in(2,3)]
    if q in('todo','inferior'):inferior()

"""Mundos discretos y catalogo de leyes. K=5 simbolos, M=5 variables observadas, un objetivo y."""
import numpy as np, itertools as it
K,M=5,5
def bases():
    B=[]
    for i in range(M):
        for a in range(1,K): B.append(('lin',a,i))
    for i,j in it.combinations(range(M),2):
        for o in ('suma','resta_ij','max','min','prod'): B.append((o,i,j))
    B.append(('cte',0,0))
    return B
BASES=bases(); NB=len(BASES); NL=NB*K          # ley = base*K + desplazamiento
def val(b,X):
    o,i,j=b
    if o=='lin': return i*X[:,j]%K
    if o=='cte': return np.zeros(len(X),int)
    a,c=X[:,i],X[:,j]
    return {'suma':(a+c)%K,'resta_ij':(a-c)%K,'max':np.maximum(a,c),'min':np.minimum(a,c),'prod':a*c%K}[o]
def pred(l,X): return (val(BASES[l//K],X)+l%K)%K
def todas(X): return np.stack([val(b,X) for b in BASES])     # NB x n
def nombre(l):
    o,i,j=BASES[l//K]; c=l%K
    return f'{i}*x{j}+{c}' if o=='lin' else (f'{c}' if o=='cte' else f'{o}(x{i},x{j})+{c}')
TIPOS=['cat','sinley','obs_tabla','obs_puerta','oc_despl','oc_period','oc_leyes','oc_empujada','oc_iid','ruido_sesgado','trampa_suma4','trampa_retardo']
def ley_binaria(r): return int(r.integers(4*M,NB-1))*K+int(r.integers(K))
def fuera(t2):
    "acuerdo maximo de una tabla KxK de dos variables con cualquier ley del catalogo"
    X=np.zeros((K*K,M),int); X[:,0]=np.repeat(range(K),K); X[:,1]=np.tile(range(K),K)
    R=(t2.reshape(-1)-todas(X))%K
    return max(np.bincount(r,minlength=K).max() for r in R)/(K*K)
def mundo(tipo,n,eps,semilla,n2=400):
    r=np.random.default_rng([semilla,TIPOS.index(tipo),n,int(round(eps*100))]); T=n+n2
    peg=r.choice([0.,.5],size=M); X=r.integers(K,size=(T,M))
    for t in range(1,T):
        m=r.random(M)<peg; X[t,m]=X[t-1,m]
    H=np.zeros(T,int); info={}
    if tipo in('cat','ruido_sesgado'):
        l=int(r.integers(NL-K)); f=pred(l,X); info['leyes']=[l]
    elif tipo=='sinley': f=r.integers(K,size=T); eps=1.
    elif tipo=='trampa_suma4':                    # visible, pero ninguna clase del sistema puede escribirla
        q=r.choice(M,4,replace=False); f=X[:,q].sum(1)%K
    elif tipo=='trampa_retardo':                  # visible en el pasado: depende de x_i(t-2)
        i,j=r.choice(M,2,replace=False); f=(np.r_[X[:2,i],X[:-2,i]]+X[:,j])%K
    elif tipo=='obs_tabla':
        i,j=r.choice(M,2,replace=False)
        while True:
            t2=r.integers(K,size=(K,K))
            if fuera(t2)<=.6: break
        f=t2[X[:,i],X[:,j]]
    else:
        while True:
            S=int(r.integers(2,4))
            if tipo in('oc_despl','oc_period'):
                b=int(r.integers(NB-1)); L=[b*K+int(c) for c in r.choice(K,S,replace=False)]
            else: L=[ley_binaria(r) for _ in range(S)]
            A=[pred(l,X) for l in L]
            if all((A[a]==A[b]).mean()<=.6 for a,b in it.combinations(range(S),2)): break
        info['leyes']=L
        if tipo=='obs_puerta':
            g=int(r.integers(M)); tab=r.permutation(np.r_[np.arange(S),r.integers(S,size=K-S)]); H=tab[X[:,g]]; info['puerta']=g
        elif tipo in('oc_despl','oc_leyes'):
            p=r.uniform(.03,.15); A=np.full((S,S),p/(S-1)); np.fill_diagonal(A,1-p); info['A']=A.tolist(); H[0]=r.integers(S)
            for t in range(1,T): H[t]=(H[t-1]+r.integers(1,S))%S if r.random()<p else H[t-1]
        elif tipo=='oc_period':
            P=int(r.integers(3,11)); fase=r.permutation(np.r_[np.arange(S),r.integers(S,size=P-S)]); H=fase[np.arange(T)%P]; info['P']=P
        elif tipo=='oc_empujada':
            g=int(r.integers(M)); v=int(r.integers(K))
            for t in range(1,T): H[t]=(H[t-1]+(X[t-1,g]==v))%S
        else: H=r.integers(S,size=T)
        f=np.stack([pred(l,X) for l in L])[H,np.arange(T)]
    mal=r.random(T)<eps
    ru=r.integers(K,size=T)
    if tipo=='ruido_sesgado': ru=(f+r.choice([1,2],p=[.8,.2],size=T))%K
    y=np.where(mal,ru,f)
    return dict(X=X,y=y,H=H,f=f,info=info,n=n)

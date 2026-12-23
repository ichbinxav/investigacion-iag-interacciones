"""Rivales para H81 y H82. Uso: rivales_h81_h82.py CARPETA_H75 parte q semilla mundos salida.json"""
import sys,json,random,time,collections
from math import comb
import numpy as np
sys.path.insert(0,sys.argv[1])
from experiment import Domain
from transfer_composition import Family,comp,pairs
parte,q,sem,W,sal=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
n={2:5,3:4}[q]; d=Domain(q,n); T=np.array(d.tables); H,S=T.shape
def clases(incluye_prim):
    ids={};lista=[]
    def pon(t):
        k=t.tobytes()
        if k not in ids: ids[k]=len(lista);lista.append(t)
        return ids[k]
    prim=[pon(t) for t in T] if incluye_prim else None
    P=np.array([[pon(T[v][T[u]]) for v in range(H)] for u in range(H)])
    return ids,np.array(lista),P
def ident(tabs,w,t,cota=10**9):
    """Consulta que minimiza la masa residual esperada (Gini con pesos). Acepta solo si queda una tabla."""
    viv=np.flatnonzero(w>0);A=tabs[viv];p=w[viv]/w[viv].sum();c=0
    while len(viv)>1:
        # bincount por (x, valor)
        cod=(A+np.arange(S)*S).ravel();m=np.bincount(cod,np.repeat(p,S),S*S).reshape(S,S)
        g=(m*m).sum(1)
        # solo sirven preguntas que separan
        sep=(A!=A[0]).any(0);g[~sep]=9e9
        x=int(g.argmin());k=A[:,x]==t[x];viv=viv[k];A=A[k];p=p[k];p=p/p.sum();c+=1
        assert len(viv)
    assert (A[0]==t).all();return c
def arbol_optimo(tabs,w):
    """Coste esperado minimo exacto (con pesos) de identificar una tabla de la clase."""
    N=len(tabs);memo={}
    grupos=[]
    for x in range(S):
        g=collections.defaultdict(int)
        for i,t in enumerate(tabs):g[t[x]]|=1<<i
        if len(g)>1 and tuple(sorted(g.values())) not in grupos:grupos.append(tuple(sorted(g.values())))
    def peso(b):
        s=0
        while b:l=b&-b;s+=w[l.bit_length()-1];b^=l
        return s
    def f(b):
        if b&(b-1)==0:return 0
        if b in memo:return memo[b]
        best=10**9;vistos=set()
        for g in grupos:
            pr=tuple(b&m for m in g if b&m)
            if len(pr)<2 or pr in vistos:continue
            vistos.add(pr);s=0
            for z in pr:
                s+=f(z)
                if s>=best:break
            best=min(best,s)
        memo[b]=best+peso(b);return memo[b]
    return f((1<<N)-1)/sum(w)
KP=int(sys.argv[7]);filas=[]
if parte=='h81':
    ids,C,P=clases(False);Pf=P.ravel();N=len(C)
    dec=collections.defaultdict(list)
    for u in range(H):
        for v in range(H):dec[P[u,v]].append((u,v))
    wc=np.bincount(Pf,minlength=N).astype(float)
    base=Family(d.tables);fria=Family([tuple(map(int,t)) for t in C])
    c_=lambda k:comb(H-k,KP-k) if k<=KP else 0
    K=6;t0=time.time()
    for i in range(W):
        r=random.Random(sem+i);iv=r.sample(range(H),4);ver=[d.tables[j] for j in iv]
        prev=0
        for t in ver:
            tab,log=base.identify(lambda x:t[x]);assert tab==t;prev+=len(log)
        reu=Family(pairs(ver));nuevas=[tuple(r.choices(iv,k=2)) for _ in range(K)]
        tt=np.array(reu.tables);cuenta=collections.Counter(comp(a,b) for a in ver for b in ver)
        ws=[cuenta[t] for t in reu.tables]
        fila=dict(q=q,seed=sem+i,prev=prev,H=len(ws),opt=arbol_optimo(reu.tables,ws),frio=[],trans=[],trans_peso=[],frio_peso=[],conj=[],pools=[])
        pools={frozenset():1}
        for u,v in nuevas:
            t=C[P[u,v]];tl=tuple(map(int,t))
            a,l=fria.identify(lambda x:tl[x]);assert a==tl;fila['frio'].append(len(l))
            a,l=reu.identify(lambda x:tl[x]);assert a==tl;fila['trans'].append(len(l))
            fila['trans_peso'].append(ident(tt,np.array(ws,float),t))
            fila['frio_peso'].append(ident(C,wc,t))
            M=np.zeros((H,H));tot2=0.
            porf=collections.defaultdict(list)
            for p,m in pools.items():
                s=len(p);a0,a1,a2=c_(s),c_(s+1),c_(s+2)
                # par (u,v): nuevos = |{u,v}\p|; la diagonal cuenta una sola primitiva
                tot2+=m*a2
                ix=list(p)
                if ix:
                    porf[s].append((ix,m))
            M+=tot2
            for s,ls in porf.items():
                a0,a1,a2=c_(s),c_(s+1),c_(s+2)
                I=np.array([x for x,_ in ls]);m=np.array([float(y) for _,y in ls])
                fil=np.zeros(H)
                for k in range(s):np.add.at(fil,I[:,k],m)
                M+=(a1-a2)*(fil[:,None]+fil[None,:])
                R=np.zeros((H,H))
                for k in range(s):
                    for k2 in range(s):np.add.at(R,(I[:,k],I[:,k2]),m)
                M+=(a0-2*a1+a2)*R
            # diagonal exacta: una sola primitiva
            dg=np.zeros(H);z=0.
            for p,m in pools.items():z+=m*c_(len(p)+1)
            dg+=z
            for s,ls in porf.items():
                I=np.array([x for x,_ in ls]);m=np.array([float(y) for _,y in ls])
                for k in range(s):np.add.at(dg,I[:,k],m*(c_(s)-c_(s+1)))
            M[np.arange(H),np.arange(H)]=dg
            M[np.abs(M)<.5]=0;assert (M>=0).all()
            w=np.bincount(Pf,M.ravel(),N);assert w[P[u,v]]>0
            fila['conj'].append(ident(C,w,t))
            nv=collections.Counter()
            for p,m in pools.items():
                for a,b in dec[P[u,v]]:
                    z=p|{a,b}
                    if len(z)<=KP:nv[z]+=m
            pools=nv;fila['pools'].append(len(pools))
        filas.append(fila)
        if i%10==9:print(q,i+1,round(time.time()-t0,1),flush=True)
    json.dump(dict(N=N,H=H,S=S,filas=filas),open(sal,'w'))
else:
    ids,B,P=clases(True);amp=Family([tuple(map(int,t)) for t in B]);N=len(B);base=Family(d.tables)
    from challenge import query
    def certificado(t):
        alt=[amp.groups[x][t[x]]&~(1<<amp.tables.index(t)) for x in range(S)]
        orden=None
        def busca(b,k):
            if not b:return True
            if k==0:return False
            if k==1:return any(not b&a for a in alt)
            j=b&-b
            for x in range(S):
                if not alt[x]&j and busca(b&alt[x],k-1):return True
            return False
        k=1
        while not busca(((1<<N)-1)&~(1<<amp.tables.index(t)),k):k+=1
        return k
    t0=time.time()
    for i in range(W):
        r=random.Random(sem+i);ver=r.sample(d.tables,4);prev=0
        for t in ver:
            tab,log=base.identify(lambda x:t[x]);prev+=len(log)
        peq=Family(pairs(ver));sp=set(peq.tables)
        prims=[u for u in d.tables if u not in sp]
        while True:
            fuera=comp(*r.sample(d.tables,2))
            if fuera not in sp and fuera not in set(d.tables):break
        w=np.full(N,.5/N)
        for t in peq.tables:w[ids[np.array(t).tobytes()]]+=.5/len(peq.tables)
        for clase,t in (('dentro',r.choice(peq.tables)),('fuera_primitiva',r.choice(prims)),('fuera_compuesta',fuera)):
            f=dict(q=q,seed=sem+i,clase=clase,prev=prev,frio=query(amp,peq,t,'cold'),guiado=query(amp,peq,t,'challenge'),
                   mezcla=ident(B,w,np.array(t)),minimo=certificado(t))
            a,l=peq.identify(lambda x:t[x]);f['ingenua']=len(l);f['ingenua_ok']=a==t;f['ingenua_rechaza']=a is None
            filas.append(f)
        if i%10==9:print(q,i+1,round(time.time()-t0,1),flush=True)
    json.dump(dict(N=N,H=H,S=S,filas=filas),open(sal,'w'))

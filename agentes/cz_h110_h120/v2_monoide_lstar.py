"""H118 V2: tamaños 39 y 45 desde la definición, y rival L* clásico. Uso: programa SALIDA"""
import sys,json,random,statistics as st
from itertools import product
from collections import deque
# --- sistemas escritos desde el enunciado, no importados: ventana deslizante de 5 o 6 bits ---
def F(k,esp):
    def f(w):
        v=([0]*k+list(w))[-k:]
        if esp and all(v):return 0
        return int(sum(v[-5:])>=3)
    return f
def moore(k,esp):
    """Autómata mínimo por refinamiento de particiones sobre las 2^k ventanas."""
    S=[tuple(x) for x in product((0,1),repeat=k)];f=F(k,esp);bl={s:f(s) for s in S}
    while True:
        sig={s:(bl[s],bl[s[1:]+(0,)],bl[s[1:]+(1,)]) for s in S};ids={}
        nb={s:ids.setdefault(sig[s],len(ids)) for s in S}
        if len(ids)==len(set(bl.values())):break
        bl=nb
    ini=bl[(0,)*k];tr={};out={}
    for s in S:tr[bl[s]]=(bl[s[1:]+(0,)],bl[s[1:]+(1,)]);out[bl[s]]=f(s)
    return ini,tr,out
def monoide(tr,lim=5000):
    q=sorted(tr);pos={s:i for i,s in enumerate(q)}
    g=[tuple(pos[tr[s][a]] for s in q) for a in (0,1)]
    e=tuple(range(len(q)));seen={e:()};c=deque([e])
    while c:
        x=c.popleft()
        for a in (0,1):
            y=tuple(g[a][i] for i in x)
            if y not in seen:
                seen[y]=seen[x]+(a,);c.append(y)
                if len(seen)>lim:return None
    return seen
def equivalente(m1,m2):
    i,t,o=m1;j,u,p=m2;s={(i,j)};c=deque(s)
    while c:
        a,b=c.popleft()
        if o[a]!=p[b]:return False
        for x in (0,1):
            z=(t[a][x],u[b][x])
            if z not in s:s.add(z);c.append(z)
    return True
def lstar(f,rng,pruebas,largo):
    """L* con contraejemplos de Rivest-Schapire; el profesor se sustituye por palabras al azar."""
    memo={}
    def ask(w):
        if w not in memo:memo[w]=f(w)
        return memo[w]
    E=[()];S=[()]
    while True:
        def row(w):return tuple(ask(w+e) for e in E)
        i=0;ids={}
        for s in S:ids.setdefault(row(s),s)
        cola=list(ids.values());S=[];rows={}
        for s in cola:rows[row(s)]=len(S);S.append(s)
        i=0;tr={}
        while i<len(S):
            t=[]
            for a in (0,1):
                r=row(S[i]+(a,))
                if r not in rows:rows[r]=len(S);S.append(S[i]+(a,))
                t.append(rows[r])
            tr[i]=tuple(t);i+=1
        out={i:ask(s) for i,s in enumerate(S)};ini=rows[row(())]
        def pred(w):
            q=ini
            for a in w:q=tr[q][a]
            return out[q]
        ce=None
        for _ in range(pruebas):
            w=tuple(rng.randrange(2) for _ in range(rng.randrange(1,largo+1)))
            if ask(w)!=pred(w):ce=w;break
        if ce is None:return (ini,tr,out),len(memo)
        lo,hi=0,len(ce)
        def al(i):
            q=ini
            for a in ce[:i]:q=tr[q][a]
            return ask(S[q]+ce[i:])
        v0=al(0)
        while hi-lo>1:
            m=(lo+hi)//2
            if al(m)==v0:lo=m
            else:hi=m
        suf=ce[hi:]
        assert suf not in E;E.append(suf)
res={}
for nom,k,esp in (('campo',5,False),('esquina',6,True)):
    A=moore(k,esp);M=monoide(A[1]);n=len(M)
    # cota inferior desde la salida: cada par de clases se separa con un contexto (x,y) corto
    f=F(k,esp);W=list(M.values())
    ctx=[(x,y) for i in range(7) for x in product((0,1),repeat=i) for j in range(7-0) for y in product((0,1),repeat=j) if i+j<=8]
    firmas=[None]*n
    firmas=[tuple(f(x+w+y) for x,y in ctx) for w in W]
    r=dict(estados=len(A[1]),simbolos=n,pares_separados_por_contextos=len(set(firmas))==n,contextos=len(ctx),palabra_mas_larga=max(map(len,W)))
    for pruebas in (100,300,1000):
        q=[];ok=0;mon=0
        for s in range(9118200,9118300):
            h,c=lstar(f,random.Random(s),pruebas,16);q.append(c);e=equivalente(h,A);ok+=e
            mm=monoide(h[1]);mon+=mm is not None and len(mm)==n
        r[f'lstar_{pruebas}']=dict(sondeos_mediana=st.median(q),min=min(q),max=max(q),exactos=ok,monoide_ok=mon,de=100)
    res[nom]=r;print(nom,r,flush=True)
json.dump(res,open(sys.argv[1],'w'),indent=1)

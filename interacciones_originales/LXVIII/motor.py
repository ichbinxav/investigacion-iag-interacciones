"""LXVIII. Sin entrenamiento. leer(a) recibe un índice o intervalo [i,j)."""
from functools import cache
from itertools import product
from pathlib import Path
import sys
import math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from refuerzo_costes import minimo, demandas

from functools import lru_cache
@lru_cache(maxsize=32)
def plan(tabla,salidas,costes,f):
    """Catálogo binario explícito. Estado = errores mínimos por fila."""
    m=len(tabla)
    @cache
    def cert(i,left):
        if not left:return 0
        j=left[0]
        return min(costes[a]+cert(i,tuple(t for t in left if tabla[t][a]==b))
                   for a,b in enumerate(tabla[i]) if tabla[j][a]!=b)
    C=[cert(i,tuple(j for j in range(m) if salidas[j]!=salidas[i])) for i in range(m)]
    @cache
    def dp(s):
        ids=[i for i,d in enumerate(s) if d<=f]
        if len({salidas[i] for i in ids})==1:
            return (0 if f else -min(C[i] for i in ids)),None,salidas[ids[0]]
        best=(math.inf,None,None)
        for a,c in enumerate(costes):
            if len({tabla[i][a] for i in ids})<2:continue
            kids=tuple(tuple(min(f+1,d+(tabla[i][a]!=b)) for i,d in enumerate(s)) for b in (0,1))
            v=c+max(dp(t)[0] for t in kids)
            if v<best[0]: best=(v,a,kids)
        return best
    return dp

def resolver(tarea,leer,f=0):
    if type(f)!=int or f<0:raise ValueError('f')
    n=tarea['n']
    if n<1:raise ValueError('n')
    c=tuple(tarea.get('costes',[1]*n))
    if len(c)!=n or any(type(v)!=int or v<=0 for v in c):raise ValueError('costes enteros positivos')
    log=[]
    def ask(a):
        b=leer(a)
        if b not in (0,1):raise ValueError('respuesta no binaria')
        log.append((a,int(b)))
        return int(b)
    def finish(y,modo,limite=None):
        return dict(salida=y,registro=log,coste=sum(price(a) for a,b in log),modo=modo,limite=limite)
    price=c.__getitem__
    if 'or' in tarea:
        if n>128 or 'costes' in tarea:raise ValueError('bloque OR hasta 128, usar tarifa or')
        price=tarea['or']
        return grupos(n,f,price,ask,finish,log)
    if 'tabla' in tarea:
        tabla=tuple(map(tuple,tarea['tabla']))
        salidas=tuple(tarea['salidas'])
        if not tabla or len(tabla)!=len(salidas) or len(set(tabla))!=len(tabla) or any(len(row)!=n or not set(row)<={0,1} for row in tabla):
            raise ValueError('catálogo binario con filas únicas')
    else:
        rules=tuple((tuple(sorted(set(g))),k) for g,k in tarea['umbrales'])
        if not rules or any(not 1<=k<=len(g) or min(g)<0 or max(g)>=n for g,k in rules):raise ValueError('umbral')
        if not f and n>6 and len(rules)>1:
            parts=componentes(rules)
            if len(parts)>1:
                answers=[None]*len(rules)
                total=0
                for rows in parts:
                    ids=sorted({i for j in rows for i in rules[j][0]})
                    local={i:a for a,i in enumerate(ids)}
                    sub=dict(n=len(ids),costes=[c[i] for i in ids],
                             umbrales=[([local[i] for i in rules[j][0]],rules[j][1]) for j in rows])
                    result=resolver(sub,lambda a:ask(ids[a]))
                    for j,v in zip(rows,result['salida']): answers[j]=v
                    if total is not None:
                        total=None if result['limite'] is None else total+result['limite']
                return finish(tuple(answers),'minimax_exceso' if total is not None else 'certificado',total)
        if len(rules)==1 or n>6 or (f and n>3):
            return escalable(n,rules,c,f,ask,finish)
        tabla=tuple(product((0,1),repeat=n))
        salidas=tuple(tuple(int(sum(x[i] for i in g)>=k) for g,k in rules) for x in tabla)
    if len(tabla)>(8 if f else 64) or n>16 or f>1:raise ValueError('catálogo fuera del límite exacto')
    dp=plan(tabla,salidas,c,f)
    s=(0,)*len(tabla)
    v=dp(s)[0]
    while True:
        _,a,kids=dp(s)
        if a is None:return finish(kids,'minimax_coste' if f else 'minimax_exceso',v)
        s=kids[ask(a)]

def componentes(rules):
    parent=list(range(len(rules)))
    def find(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    owner={}
    for j,(g,k) in enumerate(rules):
        for i in g:
            parent[find(j)]=find(owner.setdefault(i,j))
    parts={}
    for j in range(len(rules)): parts.setdefault(find(j),[]).append(j)
    return list(parts.values())

def escalable(n,rules,c,f,ask,finish):
    remaining=f
    known={}
    def bit(i):
        nonlocal remaining
        if i not in known:
            # Cada pareja contradictoria consume al menos un error.
            cnt=[0,0]
            while max(cnt)<=remaining:
                cnt[ask(i)]+=1
                if min(cnt):
                    cnt[0]-=1
                    cnt[1]-=1
                    remaining-=1
            known[i]=int(cnt[1]>cnt[0])
        return known[i]
    out=[]
    g,k=rules[0]
    w=len(g)
    window=(len(rules)==n-w+1 and 1<k<w and len(set(c))==1 and
            all(t==k and h==tuple(range(j,j+w)) for j,(h,t) in enumerate(rules)))
    for h,t in rules:
        need=[len(h)-t+1,t]
        for i in h:
            if i in known: need[known[i]]-=1
        if min(need)>0:
            order=reversed(h) if window else sorted(h,key=c.__getitem__)
            for i in order:
                if i not in known:
                    need[bit(i)]-=1
                    if min(need)<=0:break
        out.append(int(need[1]<=0))
    mode='certificado'
    bound=None
    if not f and len(rules)==1:
        mode='minimax_exceso'
        bound=sum(sorted(c[i] for i in g)[-1-max(w-k,k-1):-1])
    elif not f and window:
        mode='minimax_exceso'
        d=max(w-k,k-1)
        q,r=divmod(n-w,w+1)
        bound=c[0]*(d*(1+q)+min(d,max(0,r-2)))
    return finish(tuple(out),mode,bound)

def grupos(n,f,price,ask,finish,log):
    # Reconstrucción OR de XXXV y refuerzo de XXXVIII.
    def decode(query):
        y=[]
        while len(y)<n:
            i=len(y)
            j=min(n,i+16)
            if not query((i,j)):
                y.extend([0]*(j-i))
                continue
            while j-i>1:
                mid=(i+j)//2
                if query((i,mid)):j=mid
                else:
                    y.extend([0]*(mid-i))
                    i=mid
            y.append(1)
        return tuple(y)
    y=decode(ask)
    if not f:return finish(y,'certificado')
    history=[(i,j,b) for (i,j),b in log]
    def tariff(i,j):
        v=price((i,j))
        if type(v)!=int or v<=0:raise ValueError('tarifa')
        return v
    _,sol=minimo(y,history,f,16,tariff)
    for (i,j),copies in sol:
        for _ in range(copies):
            if ask((i,j))!=any(y[i:j]):
                return finish(decode(lambda a:sum(ask(a) for _ in range(2*f-1))>=f),'recuperado')
    if any(demandas(y,[(i,j,b) for (i,j),b in log],f)):raise RuntimeError('refuerzo incompleto')
    return finish(y,'refuerzo_minimo')

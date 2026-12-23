"""Tres alarmas con momentos públicos. Coste de acceso, sin coste del resumen."""
from pathlib import Path
import numpy as np,sys,json
from itertools import combinations
from bisect import bisect_right
src=Path(sys.argv[1]);sys.path.insert(0,str(src))
from minimo import classify
H=(7000,8000,9000)
def pendientes(n,s,q):
    return [h for h in H if classify(n,s,q,h)==2]
def oracle(a):
    # El orden de los ocultos no está disponible como canal de comunicación.
    # Al permutar dos clases distintas se conservan ambos momentos.
    # Probar subconjuntos exclusivamente dentro de cada banda.
    groups=[[] for _ in range(len(H)+1)]
    for v in a:groups[bisect_right(H,v)].append(v)
    best=0
    for g in sorted(groups,key=len,reverse=True):
        for r in range(len(g),best,-1):
            if any(not pendientes(r,sum(t),sum(v*v for v in t)) for t in combinations(g,r)):
                best=r;break
    return len(a)-best
def consulta(n,s,q,left,read,threshold=None):
    seen={-1:s/n if left is None else left,n:s/n}
    todo=list(range(n));opened={};output={}
    while True:
        targets=[h for h in pendientes(len(todo),s,q) if threshold is None or h==threshold]
        if not targets:break
        h=targets[0]
        sign=1 if s<len(todo)*h else -1
        def score(i):
            a=max(k for k in seen if k<i);b=min(k for k in seen if k>i)
            return sign*((b-i)*seen[a]+(i-a)*seen[b])/(b-a)
        i=max(todo,key=score);v=read(i)
        seen[i]=opened[i]=v;s-=v;q-=v*v;todo.remove(i)
    for h in H if threshold is None else (threshold,):
        side=classify(len(todo),s,q,h)
        output[h]=[int(opened[i]>=h) if i in opened else side for i in range(n)]
    return output,set(opened),seen[n-1] if n-1 in seen else s/len(todo)
z=np.load(src/'certificado.npz')
x=np.load(src/'potencia.npy')
ok=np.ones(int(z['size']),bool);ok[z['gaps']]=False
assert np.array_equal(ok,x>=0)
w=int(z['w']);hist={h:None for h in (*H,None)}
raw=list(zip(*(z[k].tolist() for k in ('n','s','q'))))
result=[]
for subset in np.array_split(np.arange(len(z['n'])),2):
    counts=dict(validos=0,ambiguos=0,separadas=0,union=0,juntas=0,minimo=0,optimos_ambiguos=0,errores=0)
    for j in subset:
        n,s,q=raw[j]
        if not n:
            hist=dict.fromkeys(hist);continue
        idx=j*w+np.flatnonzero(ok[j*w:(j+1)*w])
        counts['validos']+=n
        if not pendientes(n,s,q):
            hist=dict.fromkeys(hist,s/n)
            for h in H:assert np.all((x[idx]>=h)==classify(n,s,q,h))
            continue
        counts['ambiguos']+=1
        union=set()
        for h in (*H,None):
            out,opened,hist[h]=consulta(n,s,q,hist[h],lambda i:int(x[idx[i]]),h)
            if h is None:counts['juntas']+=len(opened)
            else:
                union.update(opened);counts['separadas']+=len(opened)
            for t,ans in out.items():assert np.array_equal(ans,x[idx]>=t)
        counts['union']+=len(union)
        c=oracle(x[idx].tolist());counts['minimo']+=c
        assert c<=len(opened) and c<=len(union)
        counts['optimos_ambiguos']+=int(c==len(opened))
    result.append(counts)
r=dict(partes=result,total={k:sum(a[k] for a in result) for k in result[0]})
print(r);Path('alarmas.json').write_text(json.dumps(r,indent=2)+'\n')

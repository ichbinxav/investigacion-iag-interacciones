"""Cada lectura revela un escalar en [-1,1] común a varias puntuaciones."""
import random,itertools,json
from pathlib import Path
def score(row,x):
    g,a,b,i=row
    return (a*x+b,-i)
def upper(r):return max(score(r,-1),score(r,1))
def lower(r):return min(score(r,-1),score(r,1))
def gana(w,r):
    return all(score(w,x)>=score(r,x) for x in (-1,1))
def minimo(rows,x):
    w=max(rows,key=lambda r:score(r,x[r[0]]));g=w[0]
    def fuera(t):return {r[0] for r in rows if r[0]!=g and upper(r)>t}
    A={g}|fuera(score(w,x[g]))
    if any(not gana(w,r) for r in rows if r[0]==g):return A
    B=fuera(lower(w))
    if any(score(r,x[r[0]])>lower(w) for r in rows if r[0] in B):return A
    return min(A,B,key=len)
def online(rows,read):
    seen={}
    while True:
        def up(r):return score(r,seen[r[0]]) if r[0] in seen else upper(r)
        w=max(rows,key=up);g=w[0]
        if g in seen:return w,set(seen)
        if all(gana(w,r) if r[0]==g else lower(w)>=up(r) for r in rows):return w,set(seen)
        seen[g]=read(g)
def brute(rows,x):
    for k in range(len(x)+1):
        for sub in itertools.combinations(range(len(x)),k):
            corners=itertools.product(*[(v,) if i in sub else (-1,1) for i,v in enumerate(x)])
            if len({max(rows,key=lambda r:score(r,p[r[0]])) for p in corners})==1:return k
rng=random.Random(23);hist=[0,0]
for _ in range(3000):
    n=rng.randint(1,5);x=[rng.randint(-1,1) for i in range(n)]
    rows=[(g,rng.randint(-6,6),rng.randint(-6,6),i) for i,g in enumerate(g for g in range(n) for _ in range(rng.randint(1,4)))]
    w,S=online(rows,x.__getitem__)
    k=len(minimo(rows,x))
    assert k==brute(rows,x) and w==max(rows,key=lambda r:score(r,x[r[0]])) and k<=len(S)<=k+1
    hist[len(S)-k]+=1
print(hist);Path('grupos.json').write_text(json.dumps(dict(optimo=hist[0],una_extra=hist[1]))+'\n')

"""Coste medio exacto de identificar UNA regla: entropia publicada, dos pasos, y cotas."""
import sys,math,functools,time
sys.path.insert(0,sys.argv[1]);sys.setrecursionlimit(9999)
from experiment import Domain
for q,n in [(2,5),(3,4)]:
    d=Domain(q,n);H=d.H;kmax=max(len(g) for g in d.groups)
    def prof(sel):
        @functools.lru_cache(None)
        def f(b):
            if b&(b-1)==0:return 0
            return b.bit_count()+sum(f(v) for _,v in d.parts(b,sel(b)))
        return f(d.all)/H
    ent=lambda b:max((d.entropy(b,x),x) for x in range(d.S))[1]
    gini=lambda b:min(range(d.S),key=lambda x:sum(v.bit_count()**2 for _,v in d.parts(b,x)))
    @functools.lru_cache(None)
    def LB(m,k=kmax):   # menor suma de profundidades de un arbol k-ario con m hojas
        if m<=1:return 0
        L=0
        while k**(L+1)<=m:L+=1
        extra=m-k**L; bajan=-(-extra//(k-1))
        return m*L+extra+bajan if extra else m*L
    # codicioso con anticipacion: elige x por el coste codicioso de los hijos (rollout)
    @functools.lru_cache(None)
    def g(b):
        if b&(b-1)==0:return 0
        return b.bit_count()+sum(g(v) for _,v in d.parts(b,ent(b)))
    @functools.lru_cache(None)
    def ro(b):
        if b&(b-1)==0:return 0
        x=min((x for x in range(d.S) if len(d.parts(b,x))>1),key=lambda x:sum(g(v) for _,v in d.parts(b,x)))
        return b.bit_count()+sum(ro(v) for _,v in d.parts(b,x))
    # exacto por ramificacion y poda, con limite de tiempo
    memo={};t0=time.time();LIM=float(sys.argv[2])
    class Fin(Exception):pass
    def ex(b):
        if b&(b-1)==0:return 0
        if b in memo:return memo[b]
        if time.time()-t0>LIM:raise Fin
        nb=b.bit_count();best=ro(b)-nb;vis=set();op=[]
        for x in range(d.S):
            pr=tuple(sorted(v for _,v in d.parts(b,x)))
            if len(pr)>1 and pr not in vis:vis.add(pr);op.append((sum(LB(v.bit_count()) for v in pr),sum(g(v) for v in pr),pr))
        op.sort()
        for lb,_,pr in op:
            if lb>=best:break
            s=lb
            for v in sorted(pr,key=int.bit_count):
                s+=ex(v)-LB(v.bit_count())
                if s>=best:break
            best=min(best,s)
        memo[b]=best+nb;return memo[b]
    try:e=ex(d.all)/H
    except Fin:e=None
    print(dict(q=q,H=H,entropia=prof(ent),gini=prof(gini),anticipa=ro(d.all)/H,cota_inf=LB(H)/H,exacto=e,kmax=kmax,seg=round(time.time()-t0,1)),flush=True)

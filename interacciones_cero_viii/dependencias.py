"""Optimización exacta del exceso máximo en un soporte finito explícito."""
from functools import lru_cache
from itertools import combinations,product
import random,json
def compile_policy(data,y):
    n=len(data[0]);N=tuple(range(len(data)))
    def cert(i):
        diff=[{j for j in range(n) if data[i][j]!=data[h][j]} for h in N if y[h]!=y[i]]
        if any(not d for d in diff):raise ValueError('Respuesta no identificable')
        return next(k for k in range(n+1) if any(all(d.intersection(s) for d in diff) for s in combinations(range(n),k)))
    costs=list(map(cert,N))
    @lru_cache(None)
    def dp(S):
        if len({y[i] for i in S})==1:return -min(costs[i] for i in S),None
        options=[]
        for j in range(n):
            parts={}
            for i in S:parts.setdefault(data[i][j],[]).append(i)
            if len(parts)>1:options.append((1+max(dp(tuple(t))[0] for t in parts.values()),j))
        return min(options)
    def run(read):
        S=N;c=0
        while True:
            _,j=dp(S)
            if j is None:return y[S[0]],c
            a=read(j);c+=1
            S=tuple(i for i in S if data[i][j]==a)
            if not S:raise ValueError('Fuera del soporte')
    val=dp(N)[0];ex=[]
    for i in N:
        out,c=run(data[i].__getitem__)
        assert out==y[i] and c>=costs[i]
        ex.append(c-costs[i])
    assert max(ex)==val
    return val,run
if __name__=='__main__':
    r=random.Random(23);hist={}
    for _ in range(300):
        X=r.sample(list(product(range(2),repeat=7)),r.randint(5,25))
        Y=[r.randrange(3) for x in X]
        v,_=compile_policy(X,Y);hist[v]=hist.get(v,0)+1
    # OR completo admite los mismos certificados de tamaño uno para los positivos
    X=list(product(range(2),repeat=6))
    assert compile_policy(X,list(map(max,X)))[0]==5
    print(hist);open('dependencias.json','w').write(json.dumps(hist))

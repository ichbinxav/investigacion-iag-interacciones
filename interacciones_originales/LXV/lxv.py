"""LXV. Minimiza el peor exceso sobre el certificado de cada entrada."""
from functools import cache
from itertools import product,combinations

def compila(n,f):
    X=list(product((0,1),repeat=n))
    Y=list(map(f,X))
    root=tuple(range(len(X)))
    @cache
    def final(s):
        return len({Y[i] for i in s})==1
    def cert(i):
        for k in range(n+1):
            for J in combinations(range(n),k):
                if all(Y[i]==Y[t] or any(X[i][j]!=X[t][j] for j in J) for t in root):
                    return k
    C=list(map(cert,root))
    @cache
    def dp(s):
        if final(s):return -min(C[i] for i in s),0,None
        opts=[]
        for j in range(n):
            parts=tuple(tuple(i for i in s if X[i][j]==b) for b in (0,1))
            if all(parts):
                children=list(map(dp,parts))
                opts.append((1+max(a for a,_,_ in children),1+max(b for _,b,_ in children),j))
        return min(opts)
    bound,depth,_=dp(root)
    def decide(read):
        s=root
        while not final(s):
            j=dp(s)[2]
            b=read(j)
            s=tuple(i for i in s if X[i][j]==b)
            if not s:raise ValueError('lectura incompatible')
        return Y[s[0]]
    costs=[]
    for i,x in enumerate(X):
        seen=[]
        def read(j):
            assert j not in seen
            seen.append(j)
            return x[j]
        assert decide(read)==Y[i]
        costs.append(len(seen))
    assert max(a-b for a,b in zip(costs,C))==bound and max(costs)==depth
    return decide,(len(X),bound,depth,sum(a==b for a,b in zip(costs,C)))
if __name__=='__main__':
    for name,f in [('alarma',any),('ventanas',lambda x:tuple(sum(x[i:i+4])>=2 for i in range(3))),('calculo',lambda x:(x[1+x[0]],x[3+x[0]],x[5])),('paridad',lambda x:sum(x)%2)]:
        print(name,compila(6,f)[1])

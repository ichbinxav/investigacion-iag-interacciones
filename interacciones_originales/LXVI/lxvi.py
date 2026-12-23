"""LXVI. Consultas binarias individuales exactas de coste uno."""
from itertools import product, combinations
from functools import cache

def compila(n,f):
    X=list(product((0,1),repeat=n))
    Y=list(map(f,X))
    root=tuple(range(len(X)))
    @cache
    def final(s):
        return all(Y[i]==Y[s[0]] for i in s)
    @cache
    def opciones(s):
        return {j:tuple(tuple(i for i in s if X[i][j]==v) for v in (0,1))
                for j in range(n) if len({X[i][j] for i in s})>1}
    @cache
    def minimo(s,i):
        if final(s):return 0
        return 1+min(minimo(ch[X[i][j]],i) for j,ch in opciones(s).items())
    @cache
    def arma(s):
        if final(s):return ('fin',Y[s[0]])
        for j,ch in opciones(s).items():
            if any(minimo(s,i)!=1+minimo(ch[X[i][j]],i) for i in s):continue
            kids=tuple(arma(t) for t in ch)
            if None not in kids:return (j,kids)
        return None
    tree=arma(root)
    if tree is not None:
        for i,x in enumerate(X):
            node=tree
            k=0
            while node[0]!='fin':
                node=node[1][x[node[0]]]
                k+=1
            assert node[1]==Y[i] and k==minimo(root,i)
    return tree

if __name__=='__main__':
    import sys, pathlib
    sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"LXV"))
    from lxv import compila as anterior
    for n in range(1,4):
        ok=0
        for y in product((0,1),repeat=2**n):
            f=dict(zip(product((0,1),repeat=n),y)).__getitem__
            exists=compila(n,f) is not None
            assert exists==(anterior(n,f)[1][1]==0)
            ok+=exists
        print(n,ok,2**len(y))
    for f in (any,lambda x:tuple(sum(x[i:i+4])>=2 for i in range(3)),
              lambda x:(x[1+x[0]],x[3+x[0]],x[5]),lambda x:sum(x)%2):
        print(compila(6,f) is not None,anterior(6,f)[1])

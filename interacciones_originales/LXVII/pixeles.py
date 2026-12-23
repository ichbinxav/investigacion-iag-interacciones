"""Diseño de lectura para catálogo exacto, sin consultar la entrada al diseñar."""
from sklearn.datasets import load_digits
from itertools import combinations
import numpy as np

def diseno(A):
    for k in (1,2):
        for js in combinations(range(A.shape[1]),k):
            index={tuple(row):i for i,row in enumerate(A[:,js])}
            if len(index)==len(A):return js,index
    return None

def identifica(plan,leer):
    js,index=plan
    return index.get(tuple(leer(j) for j in js))

if __name__=='__main__':
    A=load_digits().data.astype(int)
    for n in (10,20,50,100):
        B=A[:n]
        plan=diseno(B)
        if plan is None:
            print(n,'sin pareja fija')
            continue
        singles=sum(any(sum(B[:,j]==x[j])==1 for j in range(64)) for x in B)
        for i,x in enumerate(B):
            log=[]
            def leer(j):
                log.append(j)
                return x[j]
            got=identifica(plan,leer)
            assert got==i and len(log)==len(plan[0]) and np.array_equal(B[got],x)
        collisions=sum(identifica(plan,x.__getitem__) is not None for x in A[n:])
        print(n,plan[0],singles,collisions,len(A)-n)

def dos(A):
    for j in range(A.shape[1]):
        table={}
        for v in np.unique(A[:,j]):
            ids=np.flatnonzero(A[:,j]==v)
            if len(ids)==1:
                table[v]=(None,int(ids[0]))
                continue
            for k in range(A.shape[1]):
                d={A[i,k]:int(i) for i in ids}
                if len(d)==len(ids):
                    table[v]=(k,d)
                    break
            else: break
        else:return j,table
    return None

def consulta(plan,leer):
    j,table=plan
    k,d=table.get(leer(j),(None,None))
    return d if k is None else d.get(leer(k))

if __name__=='__main__':
    for n in (20,50,100):
        B=A[:n]
        plan=dos(B)
        if plan is None:
            print(n,'imposible con dos')
            continue
        counts=[]
        for i,x in enumerate(B):
            log=[]
            def pedir(j):
                log.append(j)
                return x[j]
            assert consulta(plan,pedir)==i
            counts.append(len(log))
        print(n,plan[0],sum(counts),max(counts))

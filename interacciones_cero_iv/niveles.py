"""Intervalos anidados. La función buscar no lee el valor final sin pagar sus niveles."""
import itertools as it,heapq,json
import numpy as np
from pathlib import Path
def buscar(L,H):
    n=len(L);stage=[0]*n
    heap=[(-H[i][0],i) for i in range(n)]
    heapq.heapify(heap)
    best=max((L[i][0],-i) for i in range(n))
    while heap:
        minus,i=heapq.heappop(heap)
        if (-minus,-i)<=best:return -best[1],stage
        if -best[1]==i and (not heap or (-heap[0][0],-heap[0][1])<=best):return i,stage
        stage[i]+=1
        k=stage[i]
        best=max(best,(L[i][k],-i))
        heapq.heappush(heap,(-H[i][k],i))
    raise RuntimeError()
def minimo(L,H):
    n=len(L)
    g=max(range(n),key=lambda i:(L[i][-1],-i))
    costs=[]
    for k,l in enumerate(L[g]):
        cost=k
        for i in range(n):
            if i==g:continue
            r=next((r for r,h in enumerate(H[i]) if (h,-i)<(l,-g)),None)
            if r is None:break
            cost+=r
        else:costs.append(cost)
    return g,min(costs)
def control():
    cases=list(it.combinations_with_replacement(range(3),5))
    hist=[0,0,0]
    for rows in it.product(cases,repeat=3):
        L=[r[:3] for r in rows];H=[r[::-1][:3] for r in rows]
        g,c=minimo(L,H)
        def ok(s):
            return all((H[j][s[j]],-j)<(L[g][s[g]],-g) for j in range(3) if j!=g)
        opt=min(sum(s) for s in it.product(range(3),repeat=3) if ok(s))
        i,a=buscar(L,H)
        assert i==g and ok(a) and c==opt and c<=sum(a)<=c+2
        hist[sum(a)-c]+=1
    return hist
if __name__=='__main__':
    hist=control()
    print(hist);Path('control.json').write_text(json.dumps(dict(histograma=hist))+'\n')

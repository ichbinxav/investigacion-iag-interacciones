# enumeracion exacta propia de la cota (tandas pequenas), sin importar revision.py
import itertools,numpy as np
from math import comb,floor
from scipy.stats import beta
def cota(k,T,al,s):
    M=sum(m for m,_ in T);n=sum(a for _,a in T);f=min(a/m for m,a in T);u=1. if k>=n else beta.ppf(1-al,k+1,n-k)
    return max(0,min(M,floor(n*min(1,max(u,(k+1)/n))/(f*s)+1e-9)-k))
def h(M,E,a,s):
    v=np.zeros(a+1)
    for x in range(max(0,a-M+E),min(a,E)+1):
        for y in range(x+1):v[y]+=comb(E,x)*comb(M-E,a-x)/comb(M,a)*comb(x,y)*s**y*(1-s)**(x-y)
    return v
t=0;w=0
for T in([(12,6)],[(12,4)]*2,[(12,3),(8,6)],[(20,10)]*2,[(30,5),(9,8)],[(8,4)]*4,[(40,3),(40,3)],[(25,12),(25,2)],[(60,30)]):
  for al in(.05,.04):
    for s in(1,.9,.58):
      n=sum(a for _,a in T);U=[cota(k,T,al,s)+k for k in range(n+1)]
      for E in itertools.product(*[range(m+1) for m,_ in T]):
        d=np.ones(1)
        for (m,a),e in zip(T,E):d=np.convolve(d,h(m,e,a,s))
        w=max(w,sum(d[k] for k in range(n+1) if U[k]<sum(E))/al);t+=1
print(t,'configuraciones; peor fallo/riesgo',w)

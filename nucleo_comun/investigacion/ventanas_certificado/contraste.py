# Segundo metodo: historial completo, exceso por enumeracion de testigos duales (un cero marcado por racha). Usa los pesos ya guardados.
import json,itertools,sys,time
from functools import lru_cache
from fractions import Fraction as F
sys.setrecursionlimit(10000)
for k in (3,4,5):
    J=json.load(open(f'juego_k{k}_g1.json'));w=J['pesos'];X=[format(x,f'0{k}b') for x in range(2**k)]
    Q=[(a,b) for a in range(k) for b in range(a+1,k+1)]
    dual=[]
    for x in X:
        r=[];i=0
        while i<k:
            j=i+1
            if x[i]=='0':
                while j<k and x[j]=='0':j+=1
                r.append(range(i,j))
            i=j
        dual.append([set(m) for m in itertools.product(*r)])
    def des(x,m,q):
        z=X[x][q[0]:q[1]];return 1-(z.count('1')==1 or ('1' not in z and any(q[0]<=i<q[1] for i in m)))
    coste=[len(x.replace('0',''))+len(m[0])+1 for x,m in zip(X,dual)]
    @lru_cache(None)
    def v(S,H):
        if len(S)==1:x=S[0];return w[x]*max(sum(des(x,m,q) for q in H) for m in dual[x])
        b=None
        for q in Q:
            a=tuple(x for x in S if '1' in X[x][q[0]:q[1]]);c=tuple(x for x in S if '1' not in X[x][q[0]:q[1]])
            if a and c:
                G=H|{q};t=v(a,G)+v(c,G);b=t if b is None else min(b,t)
        return b
    t=time.time();r=F(v(tuple(range(2**k)),frozenset()),sum(a*b for a,b in zip(w,coste)));print(k,float(r),'guardado',J['inferior'],r==F(J['N'])/F(J['D']),'historias',v.cache_info().currsize,round(time.time()-t,1),'s',flush=True)

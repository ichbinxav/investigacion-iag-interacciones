"""Preguntas de un canal, producto completo, costes enteros. Estado exacto (b;d_i): b=mentiras aun posibles, d_i=ventaja del valor lider.
Un mundo que voltea J sigue vivo sii suma_{J} d_i<=b; se acaba cuando todo d_i>b."""
import sys,json,itertools as it
from functools import lru_cache
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from solver import minimax
def exacto(c,f):
    m=len(c)
    @lru_cache(None)
    def V(b,d):
        best=float('inf');fin=True
        for i in range(m):
            if d[i]>b:continue
            fin=False
            s=d[:i]+(d[i]+1,)+d[i+1:];v=V(b,s)
            if d[i]>0:
                v=max(v,V(b-1,tuple(min(x,b) for x in d[:i]+(d[i]-1,)+d[i+1:])))
            best=min(best,v+c[i])
        return 0 if fin else best
    return V(f,(0,)*m)
def conj(c,f):
    c=sorted(c);return (f+1)*sum(c)+f*max(c[l]-sum(c[:l]) for l in range(len(c)))
res=dict(control=[],dif=[],n=0,menores=0,ingenua_falla=0,cota_inferior_exacta=0)
for c in ((1,1),(1,2),(1,3),(2,5),(1,1,3),(1,2,4)):
    for f in (1,2):
        S=list(it.product((0,1),repeat=len(c)))
        a=minimax([tuple(x[i] for x in S) for i in range(len(c))],c,f);assert a==exacto(c,f),(c,f)
        res['control'].append([c,f,a])
for m,M,F in ((1,3,6),(2,9,6),(3,8,4),(4,5,3),(5,3,2)):
    for c in it.combinations_with_replacement(range(1,M+1),m):
        for f in range(1,F+1):
            q=exacto(c,f);k=conj(c,f);res['n']+=1
            low=(f+1)*sum(c)+f*min(c);assert low<=q<=k,(c,f,q,k,low)
            res['cota_inferior_exacta']+=q==low
            res['ingenua_falla']+=q!=(f+1)*sum(c)+f*max(c)
            if q!=k:res['menores']+=1;res['dif'].append([c,f,q,k,low])
json.dump(res,open(sys.argv[1],'w'));print({k:v for k,v in res.items() if k!='dif'});print(res['dif'][:25])

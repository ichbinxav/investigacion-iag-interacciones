import sys, time
B=sys.argv[1]; part=int(sys.argv[2]); nparts=int(sys.argv[3]); sys.argv=[sys.argv[0],B,'x']; sys.path.insert(0,B)
from itertools import permutations
from b1_gauss import bfs, trans, inversa, gauss
from d1_sintesis import gauss_mejor
from b6_cotas_lib import proy
mini={}
def clave(v):
    m=0
    for x in v[2:]: m|=1<<x
    return v[0],v[1],m>>1
def filas(v): return (v[0]!=1)+(v[1]!=2)+sum(x!=0 for x in v[2:])
for v,k in proy(5)[0].items(): mini[clave(v)]=k-filas(v)
def cota(a,n):
    best=0
    for z in (a,trans(a,n)):
        for c1 in range(n):
            for c2 in range(c1+1,n):
                w=[(x>>c1&1)|(x>>c2&1)<<1 for x in z]; v=(w[c1],w[c2])+tuple(w[k] for k in range(n) if k!=c1 and k!=c2)
                best=max(best,filas(v)+mini[clave(v)])
        best=max(best,sum(z[i]!=1<<i for i in range(n)))
    return best
D,_=bfs(4); M=sorted(D)[part::nparts]; O=list(permutations(range(4)))
t=time.process_time(); s=[(gauss_mejor(a,4,O),cota(a,4),D[a]) for a in M]; t=time.process_time()-t
assert all(l<=d<=u for u,l,d in s)
print(part, len(M), 'gauss',sum(u for u,_,_ in s),'opt',sum(d for *_,d in s),'optimos',sum(u==d for u,_,d in s),'cert',sum(u==l for u,l,_ in s),'falsas',sum(u==l!=d for u,l,d in s),f'{t:.1f}s')

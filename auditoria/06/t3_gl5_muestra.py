# GL(5,2): mejor Gauss (como d1) frente al optimo exacto, en una muestra. Tabla completa en memoria (no se guarda).
import sys, random, time
B=sys.argv[1]; K=int(sys.argv[2]); sys.argv=[sys.argv[0],B,'x']; sys.path.insert(0,B)
import numpy as np, numba as nb
from itertools import permutations
from b1_gauss import trans, inversa, gauss
from d1_sintesis import gauss_mejor, pmh_mejor
@nb.njit(cache=False)
def completa(n, dist, cola):
    m=(1<<n)-1; root=0
    for i in range(n): root|=1<<(i*n+i)
    dist[:]=255; dist[root]=0; cola[0]=root; a=0; b=1
    while a<b:
        s=cola[a]; a+=1; k=dist[s]+1
        for j in range(n):
            f=(s>>(j*n))&m
            for i in range(n):
                if i!=j:
                    t=s^(f<<(i*n))
                    if dist[t]==255: dist[t]=k; cola[b]=t; b+=1
    return b
n=5; d=np.empty(1<<25,np.uint8); c=np.empty(9999360,np.uint32); b=completa(n,d,c)
r=random.Random(55); O=list(permutations(range(n))); O24=[tuple(r.sample(range(n),n)) for _ in range(24)]
tot={'opt':0,'g120':0,'g24':0,'pmh':0,'libro':0}; op={k:0 for k in tot}
t=time.process_time()
for _ in range(K):
    s=int(c[r.randrange(b)]); a=tuple((s>>(j*n))&31 for j in range(n)); o=int(d[s])
    v={'opt':o,'g120':gauss_mejor(a,n,O),'g24':gauss_mejor(a,n,O24),'pmh':pmh_mejor(a,n),'libro':gauss(a,n,'swap3','primera','jordan',tuple(range(n)))}
    for k in v: assert v[k]>=o; tot[k]+=v[k]; op[k]+=v[k]==o
print('muestra',K,f'{time.process_time()-t:.1f}s')
for k in tot: print(f'{k:6s} total {tot[k]} sobre optimo {100*(tot[k]/tot["opt"]-1):+.1f} % optimos {op[k]}/{K}')

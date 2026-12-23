"""Refutacion 49: conjetura del exceso (k-2)/k^2 de los reflejos. Con torsion uniforme solo importa el tamano de las fibras de f:
renombrar actos y salidas por separado no cambia nada. Basta una f por particion de k. Exacto sobre todas las permutaciones."""
import itertools as I,numpy as np
def part(n,M=None):
    M=M or n
    if n==0: yield (); return
    for a in range(min(n,M),0,-1):
        for r in part(n-a,a): yield (a,)+r
for k,W in ((3,24),(4,24),(5,24),(6,24),(7,24)):
    H=np.array(list(I.permutations(range(k))),np.int8); E={}
    for q in part(k):
        f=np.array([i for i,a in enumerate(q) for _ in range(a)]); hf=H[:,f]; z=np.tile(np.arange(k,dtype=np.int8),(len(H),1))
        for w in range(1,W+1):
            z=np.take_along_axis(hf,z,1); d=np.sort(np.bincount(z.ravel(),minlength=k))[::-1]
            for m in range(1,k):
                e=d[:m].sum()/z.size-m/k
                if e>E.get(w,(0,))[0]+1e-12: E[w]=(e,q,m)
    b=max(E.items(),key=lambda x:x[1][0]); print('k',k,'cota conjeturada %.5f'%((k-2)/k**2),'con espera 8: %.5f'%E[8][0],E[8][1:],'| peor espera',b[0],'%.5f'%b[1][0],b[1][1:],'| por espera',[round(E.get(w,(0,))[0],4) for w in range(1,13)],flush=True)

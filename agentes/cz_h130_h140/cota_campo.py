"""Cota inferior de lecturas en la regla de mayoria local (24x24): certificado minimo por programacion lineal.
Un certificado necesita, en cada cruz, >=3 celdas leidas con el valor de la mayoria. Vale para cualquier metodo,
incluso uno que conociera el campo de antemano. Tambien da un certificado entero (redondeo voraz) como cota superior."""
import sys,csv,random
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
sys.path.insert(0,sys.argv[1])
from field import world,plant,Policy
from spatial import grid,design,order_mask,resolve
from math import ceil
L=24;w=grid(L);near=[1,3,4,5,7]
vals=[plant(x,'local') for x in range(512)];pol=Policy(vals,186);mask=order_mask(L,design(L,pol)[-1])
rows=[]
for kind in('sparse','fair','dense','blocks'):
    for seed in range(23000,23012):
        x=world(seed,kind);A=np.zeros((L*L,L*L))
        maj=[int(sum(x[v[i]] for i in near)>=3) for v in w]
        for r,(v,m) in enumerate(zip(w,maj)):
            for i in near:
                if x[v[i]]==m:A[r,v[i]]=1
        s=linprog(np.ones(L*L),A_ub=csr_matrix(-A),b_ub=-3*np.ones(L*L),bounds=(0,1),method='highs');assert s.status==0
        z=np.ones(L*L);cub=A.sum(1)
        for c in np.argsort(s.x):  # quitar lo prescindible
            if np.all(cub[A[:,c]>0]>3):z[c]=0;cub-=A[:,c]
        y,r,_=resolve(pol,w,mask,x.__getitem__);assert y==maj
        rows.append(dict(campo=kind,seed=seed,metodo_autor=len(r),cota_inferior=ceil(s.fun-1e-6),certificado_hallado=int(z.sum())))
with open(sys.argv[2],'w',newline='') as f:q=csv.DictWriter(f,rows[0]);q.writeheader();q.writerows(rows)
for k in('sparse','fair','dense','blocks'):
    z=[r for r in rows if r['campo']==k];n=576*len(z)
    print(k,len(z),{c:f"{sum(r[c] for r in z)} ahorro {100*(1-sum(r[c] for r in z)/n):.2f}%" for c in('metodo_autor','cota_inferior','certificado_hallado')})

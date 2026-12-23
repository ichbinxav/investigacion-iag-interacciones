# De donde sale la diferencia de 2-3 % en posiciones releidas: compara tabla y sorteo propio por numero de positivos P.
import numpy as np
from xxxiii_regla import S,T,n
from xxxiii_simula import grupos,descod
cor=[0,1,2,4,8,16,32,64,128,129]
for f in('china','jacksboro_fault_dem','topobathy'):
    x=S[f];X=x[:len(T[f])*n].reshape(-1,n);A={}
    for i,(r,v) in enumerate(zip(T[f],X)):
        P=int(v.sum());m=r[1];s=(r[5]-r[4]+m)//m
        if s==n:continue
        u=[descod(grupos(np.random.default_rng([i,q,99]),m,s),v)[2]for q in range(4)] if P else [int((~grupos(np.random.default_rng([i,q,99]),m,s).any(0)).sum()) for q in range(4)]
        k=max(c for c in cor if c<=P);a=A.setdefault(k,[0,0,0.,0.,0]);a[0]+=1;a[1]+=r[4]-m;a[2]+=np.mean(u);a[3]+=np.var(u,ddof=1);a[4]+=P
    print(f,'P desde: bloques, releidas tabla, simuladas, z, positivos',{k:(a[0],a[1],round(a[2],1),round((a[1]-a[2])/(1.25*a[3]+1e-9)**.5,1),a[4]) for k,a in sorted(A.items())},flush=True)
# contraejemplo n=7,B=2: umbral punto a punto mayor que kappa=3
c={1:2,2:1,3:2,4:1,5:2,6:1,7:1}
for d in range(1,8):
    E={0:0,-1:0}
    for j in range(1,8):E[j]=max(E[j-1],E[j-2]+max(0,d-c[j]))
    print('n=7 B=2 d',d,'exceso',7+E[7]-4*d)

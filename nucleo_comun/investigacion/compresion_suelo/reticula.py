"""Casos pequenos de la proposicion 4: red cuadrada con metrica H en n=2 y 3. Plano mas cercano (GPTQ) frente a punto mas cercano exacto y cota de la bola."""
import numpy as np,itertools,math
g=np.random.default_rng(1);out=[]
for n in(2,3):
  for t in range(4):
    A=g.standard_normal((n,n))*np.array([3.,1.,.3][:n]);H=A.T@A;K=np.linalg.cholesky(H) # H=K K'
    X=g.random((20000,n))-.5;E=np.zeros_like(X)
    for c in range(n-1,-1,-1):
        y=X[:,c]+E[:,c+1:]@K[c+1:,c]/K[c,c];z=np.round(y);E[:,c]=X[:,c]-z
    dp=np.einsum('ij,jk,ik->i',E,H,E).mean();pt=np.array(list(itertools.product(range(-12,13),repeat=n)));best=np.full(len(X),1e9)
    for p in np.array_split(pt,max(1,len(pt)//400)):
        d=X[:,None]-p[None];best=np.minimum(best,(np.square(d@K).sum(2)).min(1))
    G=math.gamma(n/2+1)**(2/n)/((n+2)*math.pi);teo=np.square(np.diag(K)).sum()/12;cota=n*np.linalg.det(H)**(1/n)*G
    s=f'n={n} plano medido {dp:.4f} teoria {teo:.4f} | exacto {best.mean():.4f} >= bola {cota:.4f} | {best.mean()>=cota*.98}';print(s,flush=True);out.append(s)
open('reticula.txt','w').write('\n'.join(out))

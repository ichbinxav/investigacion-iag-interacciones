"""Solo desarrollo de Galaxy Zoo: cuantos votos hay y si el numero depende de las respuestas."""
import numpy as np
from scipy import stats
V=np.load('../../datos_nuevos/galaxy_zoo/desarrollo.npz')['votos'].astype(int); n=V.sum(1); f=V/n[:,None]; s=np.sort(V,1)
print('n',len(n),'percentiles 0,1,10,25,50,75,90,99,100',np.percentile(n,[0,1,10,25,50,75,90,99,100]),'con 40 o mas %.4f'%(n>=40).mean(),flush=True)
print('empates %.4f'%(s[:,2]==s[:,1]).mean(),'ventaja media relativa %.3f'%((s[:,2]-s[:,1])/n).mean())
for a,b in((20,29),(30,34),(35,39),(40,49),(50,70)):
    m=(n>=a)&(n<=b); print(a,b,m.sum(),'fracciones',f[m].mean(0).round(4))
print('spearman n con cada fraccion',[tuple(round(float(x),4) for x in stats.spearmanr(n,f[:,k])) for k in range(3)])
m=n<45; print('igual con n<45',[tuple(round(float(x),4) for x in stats.spearmanr(n[m],f[m,k])) for k in range(3)])

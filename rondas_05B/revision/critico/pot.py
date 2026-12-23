import numpy as np
S="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/resultados/sellado/"
from math import erf
Ph=lambda z:.5*(1+erf(z/2**.5))
for a,b in(('compn3','comp3'),('compn3','gptq4'),('compn3','codecq3'),('compn4','comp4'),('compn3','compn4')):
    x,y=np.load(S+a+'.npy'),np.load(S+b+'.npy');d=x-y;d=d.reshape(len(d),-1).mean(1);s=d.std(ddof=1);se=100*s/193**.5;print(a,b,'n',len(d),'d%% %.2f sd %.4f se193 %.3f'%(100*np.expm1(d.mean()),s,se),'potencia criterio -1%%: ganancia -1.7 %.2f, -1.8 %.2f, -2.1 %.2f, -2.5 %.2f'%tuple(Ph((g-1)/se-1.96) for g in(1.7,1.8,2.1,2.5)))

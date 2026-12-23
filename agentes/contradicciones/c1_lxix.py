# LXIX: puerta (lineal y arbol) contra umbral fijo hibrido regla 5; rescate contra umbral fijo
import pandas as pd, sys
from scipy.stats import binomtest
R=sys.argv[1]+'/'
g=pd.read_csv(R+'gate.csv.gz'); n=pd.read_csv(R+'new_plans.csv.gz'); r=pd.read_csv(R+'rescue_crossfit.csv.gz')
fijo=n[(n.model=='hybrid')&(n.anchor==0)&(n.rule==5)].copy(); fijo['id']=fijo.domain+':'+fijo.i.astype(str); F=fijo.set_index('id').hit
full=3713627
print('umbral fijo hybrid/0/5:',len(F),int(F.sum()),1-fijo.tokens.sum()/full)
for m in ('linear','tree'):
    x=g[(g.model==m)&(g.target==0.60)].set_index('id'); h=1-x.failure
    a=pd.concat([F.rename('f'),h.rename('g')],axis=1); assert len(a)==3205 and not a.isna().any().any()
    p,q=int(((a.f==1)&(a.g==0)).sum()),int(((a.f==0)&(a.g==1)).sum())
    print('puerta',m,int(h.sum()),round(1-x.cost.sum()/full,5),'fijo gana/pierde',p,q,'p=',binomtest(p,p+q).pvalue)
x=r[r.target==0.60].set_index('id').hit
a=pd.concat([F.rename('f'),x.rename('r')],axis=1)
p,q=int(((a.r==1)&(a.f==0)).sum()),int(((a.r==0)&(a.f==1)).sum()); print('rescate cruzado frente al fijo 3168:',int(x.sum()),p,q,binomtest(p,p+q).pvalue)

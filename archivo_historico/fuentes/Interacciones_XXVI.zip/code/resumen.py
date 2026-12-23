import pandas as pd,numpy as np
z=pd.read_csv('resultados.csv');a=pd.read_csv('raros.csv');b=pd.read_csv('cascada.csv')
assert len(a)==2436 and len(z)==3654
q=b[(b.inicio==4)|b.base.isin(['wine','tabular'])]
assert len(q)==1218
assert np.array_equal(q[['lecturas','FN','FP']].values,a[a.quantile_level==.9][['lecturas','FN','FP']].values)
u=z[z.minimo>=0]
print(u.groupby(u.base.str.split('_').str[0]).agg(n=('lecturas','size'),gasto=('lecturas','sum'),minimo=('minimo','sum')))
print(z.groupby([z.base.str.split('_').str[0],z.metodo])[['lecturas','FN','FP']].sum())
g=pd.read_csv('general.csv').query("method=='todos_4' and dataset.str.startswith('corn')",engine='python')
c=q[q.base.str.startswith('corn')];d=(c.groupby('sample').lecturas.mean()-g.groupby('sample').reads.mean()).values
assert len(d)==80
print('media,IC,gana,empata,pierde',d.mean(),np.quantile(np.random.default_rng(26).choice(d,(10000,80)).mean(1),[.025,.975]),sum(d<0),sum(d==0),sum(d>0))
print(pd.read_csv('modelos.csv').clase.value_counts())
print(c.lecturas.describe())
print(a.groupby([a.base.str.split('_').str[0],'quantile_level'])[['n','lecturas','positivos','FN','FP']].sum())

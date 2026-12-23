import pandas as pd
a=pd.read_csv('resultados.csv')
g=a.groupby('modelo').agg(N=('prueba','sum'),Q=('consultas','sum'),FN=('omitidos','sum'),mediana=('ahorro_pct','median'))
g['exitos']=((a.ahorro_pct>70)&(a.omitidos==0)).groupby(a.modelo).sum()
g['ahorro']=100*(1-g.Q/g.N)
g.to_csv('ranking.csv');print(g.to_string())
b=a[a.modelo=='XV'].copy()
print(b.sum(numeric_only=True))
print('exitos',b[(b.omitidos==0)&(b.ahorro_pct>70)].sum(numeric_only=True))
def costs(row):
 n,q=row.prueba,row.consultas
 return pd.Series(dict(eur=(n-q)*.001-n*.00005,kWh=((n-q)*1-n*.05)/3600000,limite=1-q/n))
b=pd.concat([b,b.apply(costs,axis=1)],axis=1)
print(b.to_string());print(b[['eur','kWh']].sum())
b.to_csv('economia.csv',index=False)

import pandas as pd
h=pd.read_csv('historico.csv').set_index('sector')
p=pd.read_csv('pruebas.csv')
old=pd.read_csv("economia.csv").rename(columns={"modelo":"metodo","omitidos":"omisiones"})
p=pd.concat([p,old],ignore_index=True)
p=p[(p.omisiones==0)&~p.metodo.str.startswith('oraculo')].sort_values('consultas').drop_duplicates('sector').set_index('sector')
r=h.join(p[['metodo','consultas']]);r.metodo=r.metodo.fillna('lectura completa');r.consultas=r.consultas.fillna(r.N).astype(int)
r['ahorro_XVI']=100*(1-r.consultas/r.N)
r['umbral_superado']=r.ahorro_XVI>70
r['ahorro_5_pct']=100*(1-1/5-r.positivos/r.N)
r.to_csv('comparacion.csv')
print(r[['metodo','consultas','ahorro_XVI']]);print(r.consultas.sum(),r.consultas_6.sum(),r.N.sum(),r.positivos.sum(),r.umbral_superado.sum())
assert r.umbral_superado.sum()==7 and (r.ahorro_6_pct>70).all()

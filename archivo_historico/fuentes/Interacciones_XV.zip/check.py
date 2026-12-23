import pandas as pd
a=pd.read_csv('resultados.csv')
assert len(a)==132 and (a.groupby('modelo').prueba.sum()==114765116).all()
assert a[a.modelo=='XV'].omitidos.sum()==6
assert (a.consultas<=a.prueba).all()
print('OK')

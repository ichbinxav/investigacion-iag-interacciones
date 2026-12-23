import pandas as pd,numpy as np
d=pd.read_csv('decisiones.csv');z=pd.read_csv('resultados.csv')
for (g,t,m),a in pd.read_csv('certificados.csv').groupby(['grupo','tarifa','metodo']):
 v=np.full((171,4),-1)
 v[a.muestra-1,a.parametro]=a.positivo
 fee=[5,20,20,10] if t=='Urbandale' else [15,25,25,15]
 assert (v>=0).sum(0)@fee==z.query('grupo==@g and tarifa==@t and metodo==@m').USD.item()
 for _,end,w,mask,y in d[d.grupo==g].itertuples(index=False,name=None):
  u=v[end-w:end,[i for i in range(4) if mask>>i&1]]
  assert (1 in u) if y else (u==0).all()
print('OK')

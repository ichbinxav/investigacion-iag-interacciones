import pandas as pd
d=pd.read_csv('data/XVI_comparacion.csv')
r=[]
for cost in [.00001,.001,1,100]:
 for _,a in d.iterrows():
  N=a.N;q=a.consultas
  # Decision cost of 0.00005 EUR / row, annual/per dataset fixed deployment EUR 5000.
  bruto=(N-q)*cost;neto=bruto-N*.00005-5000
  r.append([a.sector,N,q,cost,bruto,neto,neto/(N*cost)])
pd.DataFrame(r,columns='sector N consultas coste_unitario_EUR bruto_EUR neto_EUR ahorro_neto'.split()).to_csv('anteriores.csv',index=False)

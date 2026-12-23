import pandas as pd,numpy as np
a=pd.read_csv('baumgartner2019_reaction_data.csv')
p=pd.read_csv('baumgartner2019_compound_info.csv').set_index('name')['price (CHF)'].to_dict()
cat=['Precatalyst','N-H nucleophile ','Base','Make-Up Solvent ID']
a['entrada']=a[cat].apply(lambda r:sum(p[x] for x in r),axis=1)
d=pd.read_csv('campanas.csv');m=pd.read_csv('mezcla.csv')
out=[]
for fee in [25,100,250]:
 b=d[(d.tarifa==fee)&(d.metodo!='XVII_dos_pasos')].groupby('metodo').neto_CHF.sum()/12
 f=a[a['Reaction Yield']>=70].groupby(cat[1]).entrada.min().sum()+4*fee
 out.append([fee,b.idxmin(),b.min(),m[m.tarifa==fee].coste_CHF.sum(),f,1-f/b.min()])
z=pd.DataFrame(out,columns='tarifa mejor referencia XVII minimo_oraculo techo'.split());print(z);z.to_csv('limites.csv',index=False)
print(a['Reaction Yield'].ge(70).sum())

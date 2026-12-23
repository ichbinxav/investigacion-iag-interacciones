import pandas as pd,numpy as np
from bench import tariffs
old=pd.read_csv('xxxi/selected.csv')
gate=pd.read_csv('gate.csv');r=pd.read_csv('residual.csv');rows=[]
# Signed measurements cost a surcharge over unsiged counterpart. Not real instrument prices.
for tid,(o,q,w,bit,v) in enumerate(tariffs):
 a=old[(old.tariff==tid)&(old.scope=='all')][['base','b','calls','cost']].rename(columns={'calls':'old_calls','cost':'old_cost'})
 g=gate[(gate.tariff==tid)&(gate.type=='discount')][['base','b','calls','cost']].rename(columns={'calls':'gate_calls','cost':'gate_cost'})
 h=r.copy();h['res_cost']=h['or']*o+h['count']*q+h['weighted']*w+h.bits*bit+h.volume*v
 h['res_calls']=h.calls
 # Tariff 0 equal; 1 add 0.5 per signed; 2 add 2
 h['res_cost']+=h.signed*[0,.5,2][tid]
 m=a.merge(g,on=['base','b']).merge(h[['base','b','res_cost','res_calls']],on=['base','b']).sort_values(['base','b'])
 for base,d in m.groupby('base'):
  s=np.zeros(3);costs=d[['old_cost','gate_cost','res_cost']].values;calls=d[['old_calls','gate_calls','res_calls']].values
  for i,c in enumerate(costs):
   j=int(np.argmin(s));rows.append([tid,base,int(d.iloc[i].b),j,calls[i,j],c[j],*c])
   s=.95*s+c
out=pd.DataFrame(rows,columns=['tariff','base','b','method','calls','cost','old_cost','gate_cost','res_cost'])
out.to_csv('hybrid.csv',index=False)
print(out.groupby('tariff')[['calls','cost','old_cost','gate_cost','res_cost']].sum())

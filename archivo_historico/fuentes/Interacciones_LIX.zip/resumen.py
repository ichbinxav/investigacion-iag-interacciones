import pandas as pd
from math import comb
print('inferior',next(m for m in range(80) if 1000*16**m>=999*comb(256,15)*sum(comb(m,i)*15**i for i in range(5))))
for f in ['retry','retry78','extra']:
 d=pd.read_csv(f+'.csv')
 print(f,len(d),d.feasible.sum(),d.wrong.sum(),d.ms.quantile([.5,.95,.99]).to_list())
 print(d.groupby(['k','mode']).feasible.sum().unstack())

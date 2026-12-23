import json,pandas as pd,numpy as np
from report import grade
d=dict(map(json.loads,open('capped.jsonl')));rows=[]
for i,g,a in map(json.loads,open('gen.jsonl')):
 opts={k:(r[0],r[1]) for k,r in a.items()}
 for k in ['full','mix']:opts[k+'512']=(d[i].get(k,a[k][0]),min(512,a[k][1]))
 base=grade(a['full'][0],g)[0]
 oracle=min((n,k) for k,(s,n) in opts.items() if grade(s,g)[0]>=base)[1]
 opts['oracle']=opts[oracle];opts['cheapest']=min(opts.values(),key=lambda x:x[1])
 for k,(s,n) in opts.items():
  em,f=grade(s,g);rows.append([i,k,n,em,f,int(em>base),int(em<base)])
d=pd.DataFrame(rows,columns='i method tokens correct f1 gain lost'.split());d.to_csv('third.csv',index=False)
a=d.groupby('method').sum(numeric_only=True);a.f1/=100;a['saving']=1-a.tokens/a.loc['full','tokens'];print(a)

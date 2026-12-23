import ast,pandas as pd,pyarrow.parquet as pq,numpy as np
from retrieval import parts
from select62 import prompt,length
p=pq.read_table('/mnt/data/hp4.parquet').slice(6200,1205).to_pylist();df=pd.read_csv('/mnt/data/LXII/hotpot.csv')
out=[]
for _,r in df.iterrows():
 i=int(r.i);s=p[i-6200];q,t,d=parts(s);ids=ast.literal_eval(r.ids);g=set(s['supporting_facts']['title'])
 out.append([i,r.method,length(prompt(q,d,ids)),int(g<={t[j] for j in ids})])
a=pd.DataFrame(out,columns=['i','method','tokens','hit']);a.to_csv('hotpot_prior_replay.csv',index=False)
b=a.groupby('method')[['tokens','hit']].sum();b['saving']=1-b.tokens/b.loc['full','tokens'];print(b)

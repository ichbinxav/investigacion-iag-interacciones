import pyarrow.parquet as pq,pandas as pd, json, numpy as np,string,re,collections
from tokenizers import Tokenizer
tok=Tokenizer.from_file('tokenizer.json').compile()
def length(x):return len(tok.encode(x).ids)
def normalize(x):
 return re.sub(r'\b(a|an|the)\b',' ',''.join(' ' if c in string.punctuation else c for c in x.lower())).split()
def grade(x,y):
 a,b=normalize(x),normalize(y)
 if (a in [['yes'],['no']] or b in [['yes'],['no']]) and a!=b:return 0,0
 common=sum((collections.Counter(a)&collections.Counter(b)).values())
 return int(a==b),2*common/max(1,len(a)+len(b))
import ast
a=pd.read_csv('domain.csv');out=[]
for k,r,g,elapsed in map(json.loads,open('external.jsonl')):
 for row in a[a.id==k].itertuples():
    ix=ast.literal_eval(row.indices);v=max((r[j] for j in ix),default=[0,''])[1]
    out.append([k,row.method,row.tokens,row.hit,*grade(v,g),v,g])
b=pd.DataFrame(out,columns='id method tokens hit em f1 pred gold'.split());b.to_csv('external.csv',index=False)
print(b.groupby('method')[['tokens','hit','em','f1']].sum())

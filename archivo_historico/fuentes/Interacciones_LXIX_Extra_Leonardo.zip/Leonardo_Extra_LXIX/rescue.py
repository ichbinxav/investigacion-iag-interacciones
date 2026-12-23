"""Rescue sentences selected by the all-document model. Retrospective grid."""
import numpy as np,pandas as pd,gzip,json,csv
from tokenizers import Tokenizer
tok=Tokenizer.from_file('/mnt/data/Leonardo_LXVIII/q63tok').compile()
S=[json.loads(l) for l in gzip.open('/mnt/data/Leonardo_LXVIII/questions.jsonl.gz','rt')]
a=pd.read_csv('new_plans.csv.gz');a=a[(a.model=='hybrid')&(a.anchor==0)&a.rule.isin([5,10,20])]
b=pd.read_csv('alldoc_plans.csv.gz');b=b[b.rule.isin([20,30,50,75,100])]
v={(r.domain,r.i,r.rule):set(map(tuple,json.loads(r.plan))) for r in a.itertuples()}
w={(r.domain,r.i,r.rule):set(map(tuple,json.loads(r.plan))) for r in b.itertuples()}
out=[]
for s in S:
 d,i=s['domain'],s['index'];t=s['titles'];B=s['sentences'];g=set(zip(s['support']['title'],s['support']['sent_id']))
 prior={j for j,l in s['plans']['prior']}
 cache={}
 def cost(p):
  key=frozenset(p)
  if key not in cache:
   p=sorted(p);txt='\n'.join(t[j]+'\n'+''.join(B[j][l] for a,l in p if a==j) for j in sorted({a for a,l in p}))
   cache[key]=(len(tok.encode('Answer the question with a short answer.\nQuestion: '+s['question']+'\nContext: '+txt+'\nAnswer:').ids),int(g<={(t[j],l) for j,l in p}))
  return cache[key]
 for r in [5,10,20]:
  base=v[d,i,r];basec=cost(base)[0]
  for s2 in [20,30,50,75,100]:
   h=w[d,i,s2]
   for typ in ['outside','all']:
    add={z for z in h-base if typ=='all' or z[0] not in prior}
    for cap in [20,50,100,200]:
     p=base|add
     if cost(p)[0]-basec>cap:p=base
     c,y=cost(p);out.append([s['id'],r,s2,typ,cap,c,y,json.dumps(sorted(p))])
with gzip.open('rescue_plans.csv.gz','wt') as f:w=csv.writer(f);w.writerow(['id','base','rescue','type','cap','cost','hit','plan']);w.writerows(out)
a=pd.DataFrame(out,columns=['id','base','rescue','type','cap','cost','hit','plan']);b=a.groupby(['base','rescue','type','cap'])[['cost','hit']].sum();b['saving']=1-b.cost/3713627;b.to_csv('rescue_summary.csv');print(b[b.saving>=.6].sort_values(['hit','saving'],ascending=False).head(12))

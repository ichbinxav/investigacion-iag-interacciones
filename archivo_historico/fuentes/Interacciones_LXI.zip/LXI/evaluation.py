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
def run(base,sets,qa,ll):
 rows=pq.read_table('../hp4.parquet').slice(base,100).to_pylist();results=[]
 links={r[0]:r[1] for r in map(json.loads,open(ll))} if ll else {}
 for line,rd in zip(open(sets),open(qa)):
    p=json.loads(line);i=p['i'];j,res,ms=json.loads(rd);assert i==j
    s=rows[i-base];q=s['question'];t=s['context']['title'];d=[a+'\n'+''.join(b) for a,b in zip(t,s['context']['sentences'])]
    def size(ix):return length(q+'\n'+'\n'.join(d[l] for l in ix))
    budget=size(range(len(d)))//2
    if i in links:
        use=[]
        for j in np.argsort(-np.array(links[i])):
            if size(use+[j])<=budget:use.append(int(j))
        p['sets']['ll2_doc']=use
    for m,ix in p['sets'].items():
        pred=max((res[l] for l in ix),default=[0,''])[1]
        em,f1=grade(pred,s['answer'])
        results.append([i,m,size(ix),int(set(s['supporting_facts']['title'])<={t[b] for b in ix}),em,f1,pred,s['answer'],int(i in links)])
 a=pd.DataFrame(results,columns='i method tokens evidence em f1 pred gold has_ll2'.split())
 a.to_csv('results'+str(base)+'.csv',index=False)
 for b in [a,a[a.has_ll2==1]]:
    print(base,b.i.nunique());print(b.groupby('method')[['tokens','evidence','em','f1']].sum())
run(4200,'selections.jsonl','deepset.jsonl','microsoft.jsonl')
import os
run(6200,'pairs.jsonl','pdqa.jsonl','pdll.jsonl' if os.path.exists('pdll.jsonl') else '')

import json,csv,gzip,hashlib,sys
from pathlib import Path
import pyarrow.parquet as pq
D=Path('/mnt/data/LXVII'); O=Path(__file__).parent

def rows(name):
 return list(csv.DictReader(gzip.open(D/name,'rt')))
br={(r['domain'],int(r['i']),int(r['rule'])):json.loads(r['plan']) for r in rows('bridge.csv.gz') if int(r['rule']) in [-1,3,20]}
cf={(r['domain'],int(r['i']),int(r['target'])):json.loads(r['plan']) for r in rows('crossfit.csv.gz')}
matched={(r['domain'],int(r['i']),r['budget'],r['method']):json.loads(r['selected']) for r in rows('matched.csv.gz')}
bm={(d,i):sorted(v['bm25_2']) for d,i,v in json.load(open(D/'plans.json'))}
count=0
with gzip.open(O/'questions.jsonl.gz','wt',encoding='utf-8') as f:
 for d,path,start,n in [('wiki','/tmp/wiki.parquet',7500,2000),('hot','/mnt/data/hp4.parquet',6200,1205)]:
  for i,s in enumerate(pq.read_table(path).slice(start,n).to_pylist(),start):
   t=s['context']['title'];b=s['context']['sentences'];p={(j,k) for j,ss in enumerate(b) for k in range(len(ss))};key=(d,i)
   def render(indices):
    z=sorted(set(map(tuple,indices)));assert set(z)<=p
    return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in z if a==j) for j in sorted(set(a for a,l in z)))
   plans={'full':sorted(p),'A':br[*key,3],'B':br[*key,3 if d=='wiki' else 20],'prior':br[*key,-1],'crossfit':cf[*key,60],'C':cf[*key,63],'D':cf[*key,65],'bm25_docs':sorted((j,k) for j,k in p if j in bm[key])}
   for label in 'AB':
    for m in ['BM25','TFIDF','RRF']:plans[label+'_'+m.lower()]=matched[*key,label,m]
   r=dict(id=d+':'+str(i),domain=d,index=i,question=s['question'],gold=s['answer'],titles=t,sentences=b,support=s['supporting_facts'],plans=plans)
   # Validate all selections against raw source. No gold or support in rendering.
   for v in plans.values():render(v)
   f.write(json.dumps(r,ensure_ascii=False)+'\n');count+=1
assert count==3205
print(count,'questions',Path('questions.jsonl.gz').stat().st_size)

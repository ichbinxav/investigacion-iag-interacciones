import json,collections,random,statistics,csv
from pathlib import Path
src=Path(__file__).parent
rows=[r for p in sorted((src/'validation').glob('*.json')) for r in json.loads(p.read_text())['out']]
assert len(rows)==90*6
assert all(x['solutions']==11 for x in rows)
def group(n,ty,me):return sorted([x for x in rows if x['n']==n and x['type']==ty and x['method']==me],key=lambda x:x['seed'])
def vals(rs,met):return [r['prep_ops']+r['operations'] if met=='total_ops' else r[met] for r in rs]
def compare(a,b,met):
 x,y=vals(a,met),vals(b,met);assert len(x)==len(y)
 point=100*(1-sum(x)/sum(y));r=random.Random(741);v=[]
 for _ in range(5000):
  ids=r.choices(range(len(x)),k=len(x));v.append(100*(1-sum(x[i] for i in ids)/sum(y[i] for i in ids)))
 v.sort();return dict(saving=point,ci95=[v[125],v[4874]],wins=sum(a<b for a,b in zip(x,y)),ties=sum(a==b for a,b in zip(x,y)))
summary=[]
for n in (7,8,9):
 print('\nN',n)
 for ty in ('learned','equal','equal_bytes'):
  for me in ('bfs','scan:1024'):
   rr=group(n,ty,me);s=dict(n=n,type=ty,method=me,**{k:statistics.mean(vals(rr,k)) for k in ('entries','payload_bytes','operations','tail_ms','total_ops','length','pairHits','directHits')});summary.append(s)
   print(ty,me,'ops',round(s['operations'],1),'ms',round(s['tail_ms'],4),'tot',round(s['total_ops'],1),'entries',round(s['entries']),'bytes',round(s['payload_bytes']),'length',round(s['length'],1),'pairs',round(s['pairHits'],1))
 print('LEARNED SCAN VS LEARNED BFS / EQUAL SCAN / BYTE SCAN')
 a=group(n,'learned','scan:1024')
 for ty,me in (('learned','bfs'),('equal','bfs'),('equal','scan:1024'),('equal_bytes','scan:1024')):
  b=group(n,ty,me)
  print(ty,me,[(k,round((c:=compare(a,b,k))['saving'],2),[round(x,2) for x in c['ci95']],c['wins']) for k in ('operations','tail_ms','total_ops')])
with (src/'summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
with (src/'validation_rows.csv').open('w',newline='') as f:
 flat=[{**{k:v for k,v in x.items() if k!='work'},**x['work']} for x in rows];w=csv.DictWriter(f,fieldnames=flat[0]);w.writeheader();w.writerows(flat)

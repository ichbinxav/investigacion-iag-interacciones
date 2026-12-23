import csv,json
from collections import Counter
def table(path):
 with open(path+'.csv') as f:return list(csv.DictReader(f))
a=table('test')
def summary(method):
 rows=[r for r in a if r['method']==method]
 return {int(r['i']): r for r in rows}
x=summary('mix');y=summary('full');z=summary('matched')
s={i:(int(y[i]['tokens']),int(x[i]['tokens']),int(x[i]['hit'])) for i in x}
for r in table('replay'):s[int(r['i'])]=tuple(map(int,[r['full'],r['tokens'],r['hit']]))
b=table('aps');f={r['i']:int(r['tokens']) for r in b if r['method']=='full'}
for r in b:
 if r['method']=='mix':s[int(r['i'])]=(f[r['i']],int(r['tokens']),int(r['hit']))
assert sorted(s)==list(range(5500,10576))
print('same policy',len(s),[sum(v[k] for v in s.values()) for k in range(3)],'overhalf',sum(2*t>q for q,t,h in s.values()))
print('identical selections',sum(v['matched']==v['mix'] for i,v in map(json.loads,open('sets.jsonl'))))
print('mix extra by count',Counter(r['extra'] for r in x.values()))
print('rescue without all',sum(v['hit']=='1' and summary_top[i]['hit']=='0' and int(v['docs'])<10 for summary_top in [summary('top')] for i,v in x.items()))
for m in ['mix','top','doc','matched','pair']:
 print(m,Counter((r['n'],r['hit']) for r in summary(m).values()))
for p in ['frontier','aps','hotpot']:
 a=table(p)
 for m in sorted(set(r['method'] for r in a)):
    t=sum(int(r['tokens']) for r in a if r['method']==m)
    print(p,m,t,sum(int(r['hit']) for r in a if r['method']==m),round(100*(1-t/sum(int(r['tokens']) for r in a if r['method']=='full')),3))

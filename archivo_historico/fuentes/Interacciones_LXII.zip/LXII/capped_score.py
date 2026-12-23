from report import json,grade,csv
a=list(map(json.loads,open('gen.jsonl')))
b=list(map(json.loads,open('capped.jsonl')))
assert len(a)==len(b)==100
out=[]
for (i,gold,p),(j,y) in zip(a,b):
 assert i==j
 for m in ['full','mix']:
    assert (p[m][1]>512)==(m in y)
    r=y.get(m,p[m][0]);out.append((i,m,r,min(p[m][1],512),*grade(r,gold)))
with open('capped.csv','w') as f:
 w=csv.writer(f);w.writerow('i method pred tokens em f1'.split());w.writerows(out)
for m in ['full','mix']:
 x=[v for v in out if v[1]==m];print(m,*[sum(v[k] for v in x) for k in (3,4,5)])

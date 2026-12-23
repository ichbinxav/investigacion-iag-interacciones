import csv
r=list(csv.DictReader(open('results.csv')))
assert len(r)==24
for s in ('clean','burst','early','window'):
 d={k:sum(int(a[k]) for a in r if a['scenario']==s) for k in list(r[0])[2:]}
 print(s,d,'savings',*[round(100*(1-d['XLI']/d[m]),2) for m in ['XL','repeat']])
for a in r:
 if a['scenario']=='clean':print(a['data'],round(100*(int(a['XLI'])/int(a['lower'])-1),2))

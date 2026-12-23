import csv
rows=list(csv.DictReader(open('results.csv')))
for name,r in [('total',rows),('new',rows[4:7]),('old',rows[:4])]:
 d={k:sum(int(a[k]) for a in r) for k in rows[0] if k!='source'}
 print(name,d, 'gap',d['joint']/d['lb']-1,'gain',1-d['joint']/d['old'])

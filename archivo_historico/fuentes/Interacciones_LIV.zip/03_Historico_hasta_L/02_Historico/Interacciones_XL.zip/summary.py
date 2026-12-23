import csv
rows=list(csv.DictReader(open('xl.csv')))
for name,r in [('all',rows),('new',rows[14:])]:
 d={k:sum(int(a[k]) for a in r) for k in rows[0] if k!='source'}
 print(name,d,'gap',d['clean']/d['lb']-1,'saving',1-d['clean']/d['repeat'])
for a in rows:print(a['source'],round(100*(int(a['clean'])/int(a['lb'])-1),2))

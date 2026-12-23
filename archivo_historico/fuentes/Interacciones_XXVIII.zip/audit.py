import csv
def rows(p):
 return list(csv.DictReader(open(p+'.csv')))
a=rows('prueba');t=rows('todos');l=rows('localiza')
assert len(a)==2925 and len(t)==15600 and len(l)==975
dic={(r['base'],r['b'],r['k']):r for r in t}
for r in a:
 q=dic[r['base'],r['b'],r['k']]
 assert r['c0']==q['reciente'] and r['minimo']==q['minimo']
for p in ['exact','stress']:
 data=list(csv.reader(open(p+'.csv')))
 assert len(data)==(442 if p=='exact' else 696)
 for row in data:
  n,w,k,v,g=map(int,row[:5]);d=max(w-k,k-1)
  assert v==g==d*((n+1)//(w+1))+(min(d,max(0,(n-w)%(w+1)-2)) if d<w-1 else 0)
print('OK')
for k in range(1,17):
 z=[r for r in t if int(r['k'])==k]
 print(k,*[sum(int(r[col]) for r in z) for col in ['reciente','minimo','ocultos']])

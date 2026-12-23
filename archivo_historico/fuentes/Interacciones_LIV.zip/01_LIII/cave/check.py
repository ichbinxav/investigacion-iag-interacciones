import csv
rows=list(csv.DictReader(open('results.csv')))
assert len(rows)==41*29
assert len(set(i['scene'] for i in rows))==29
for method in ['diff','curve']:
 for t in range(16,32):
  sel=[r for r in rows if r['method']==method and int(r['count'])==t]
  assert len(sel)==29
  print(method,t,sum(int(r['bad_global']) for r in sel),sum(int(r['bad_band']) for r in sel),sum(float(r['rmse']) for r in sel)/29)
assert sum(int(r['bad_band']) for r in rows if r['method']=='LII')==20

import csv,collections
for f in ['triple','gain']:
 try:r=list(csv.DictReader(open(f+'.csv')))
 except FileNotFoundError:continue
 for z in [r[:975],r[975:],r]:
  print(f,len(z),{k:sum(int(a[k]) for a in z)for k in r[0] if k not in ('base','b','plan')})

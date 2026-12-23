from math import exp,log,sqrt
import csv
rows=list(csv.DictReader(open('localiza.csv')))
total=best=bound=0
for f in sorted(set(r['base'] for r in rows)):
 data=[r for r in rows if r['base']==f]
 T=len(data);eta=sqrt(8*log(15)/T);loss=[0]*15
 for r in data:
  w=[exp(-eta*v/255) for v in loss]
  cost=[int(r['c'+str(i)]) for i in range(15)]
  total+=sum(a*b for a,b in zip(w,cost))/sum(w)
  loss=[a+b for a,b in zip(loss,cost)]
 best+=min(loss);bound+=255*sqrt(T*log(15)/2)
print(total,best,bound)

from run import sources,load
from random import Random
from fractions import Fraction
import csv
rows=[]
for tag,N,pos,unit,digest in sources:
    a,gold=load(tag,N,pos,digest)
    rnd=Random(52)
    used=Fraction(0)
    for row in a:
        tie=rnd.randrange(2)
        winner=int(sum(row)>5) if sum(row)!=5 else tie
        r=5 if winner==tie else 6
        w=row.count(winner)
        used+=Fraction(11*r,w+1)
    rows.append(dict(data=tag,full=10*N,mean_labels=float(used),expected_usd_avoided=(10*N-float(used))*unit))
print(rows)
with open('exact.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

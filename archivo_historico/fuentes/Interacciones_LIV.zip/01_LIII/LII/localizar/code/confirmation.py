"""Fresh Monte Carlo, one case per x, iid mixture of three fault mechanisms."""
from evaluate import test
from stop import *
import csv
rng=np.random.default_rng(5153)
rows=[]
for i in range(2500):
    x=np.zeros(256);x[rng.choice(256,15,replace=False)]=rng.uniform(80,120,15)*rng.choice([-1,1],15)
    f=rng.choice(['early','late','spike_val'])
    ok,v,_,_=test(rng,x,f)
    wrong=ok and not np.array_equal(x!=0,v!=0)
    rows.append([i,f,int(ok),int(wrong)])
with open('confirmation.csv','w') as fout:
    w=csv.writer(fout);w.writerow(['id','fault','accepted','wrong']);w.writerows(rows)
for m in ('early','late','spike_val','all'):
    sel=[r for r in rows if r[1]==m or m=='all']
    acc=sum(r[2] for r in sel);bad=sum(r[3] for r in sel)
    print(m,len(sel),acc,bad,(1-.05**(1/acc) if acc and not bad else None))

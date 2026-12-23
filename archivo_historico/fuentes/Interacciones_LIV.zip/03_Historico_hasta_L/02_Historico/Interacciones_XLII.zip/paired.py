import csv,itertools,numpy as np
rng=np.random.default_rng(42)
rows=list(csv.DictReader(open('results.csv')))
for sc in ['clean','burst','early','window','drift']:
 r=[a for a in rows if a['scenario']==sc]
 for baseline in ['XLI','XL','repeat']:
    v=np.array([1-int(a['XLII'])/int(a[baseline]) for a in r])
    p=np.mean([abs(v@sign)>=abs(v.sum())-1e-10 for sign in itertools.product([-1,1],repeat=7)])
    print(sc,baseline,round(v.mean()*100,2),np.round(100*np.quantile(rng.choice(v,(20000,7)).mean(1),[.025,.975]),2),p,min(1,15*p))

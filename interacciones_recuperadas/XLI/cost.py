import csv,sys
# args variable price per logical OR call and extra overhead of XLI per scenario
rows=list(csv.DictReader(open('results.csv')))
for s in ('clean','burst','early','window'):
 d={k:sum(int(a[k]) for a in rows if a['scenario']==s) for k in ('XL','XLI','repeat')}
 for k in ('XL','repeat'):
    diff=d[k]-d['XLI']
    print(s,k,'avoided',diff,'max relative price',d[k]/d['XLI'],'net' if len(sys.argv)==3 else 'no price supplied',diff*float(sys.argv[1])-float(sys.argv[2]) if len(sys.argv)==3 else '')

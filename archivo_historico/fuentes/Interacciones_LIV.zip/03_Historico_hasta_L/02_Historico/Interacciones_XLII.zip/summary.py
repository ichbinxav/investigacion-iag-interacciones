import csv
def stats(fn):
 rows=list(csv.DictReader(open(fn)))
 assert len(rows)==35
 for sc in ('clean','burst','early','window','drift'):
    z=[r for r in rows if r['scenario']==sc]
    a={k:sum(int(r[k]) for r in z) for k in z[0] if k not in ('name','scenario')}
    print(sc,a,round(100*(a['XLII']/a['policyfloor']-1),2))
 for n in {r['name'] for r in rows}:
    s=[r for r in rows if r['name']==n]
    print(n,round(100*(int(s[0]['XLII'])/int(s[0]['lower'])-1),2),[round(100*(int(r['XLII'])/int(r['policyfloor'])-1),2) for r in s])
if __name__=='__main__':stats('results.csv')

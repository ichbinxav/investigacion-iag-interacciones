from stop import *
import csv,collections
sums=collections.defaultdict(lambda:np.zeros(10))
rows=list(csv.DictReader(open('trials.csv')))
orig=list(csv.DictReader(open('original_L.csv')))
old=[d for d in rows if d['method']=='L']
assert len(rows)==5500 and len(orig)==len(old)==2500
for a,b in zip(orig,old):
    assert a['k']==b['k'] and a['fault']==b['mode'] and a['accepted']==b['accepted'] and a['reported']==b['reported']
for d in rows:
    a=sums[int(d['k']),d['mode'],d['method']]
    a+=[1,*[float(d[j]) for j in ('correct_raw','correct_accept','wrong_accept','reported','fp_in_maps','fn_in_maps','prefix','seconds','accepted')]]
with open('summary.csv','w') as f:
    w=csv.writer(f);w.writerow('k mode method n correct_raw correct_accept wrong_accept reported fp_in_maps fn_in_maps avg_prefix avg_seconds accepted'.split())
    for key,a in sums.items():
        a[[7,8]]/=a[0]
        w.writerow([*key,*a])
        print(*key,a.round(5))
print('Upper risk',upper_risk())

import csv,collections
from core63 import *
r=list(csv.DictReader(open('paired.csv')))
def total(key):return sum(float(a[key]) for a in r)
assert len(r)==len(set(a['i'] for a in r))==150
print('historical 150',collections.Counter((a['EM0'],a['EM1']) for a in r))
for k in ('tokens0','tokens1','out0','out1','cpu0','cpu1','selector'):print(k,total(k))
rows=list(csv.DictReader(open('quality.csv')))
for m in ['full','mix','ll2','doc','matched']:
 s=[a for a in rows if a['method']==m and int(a['i'])<5520];assert len(s)==20
 print('20',m,*[sum(float(a[k]) for a in s) for k in ['em','tokens','total_cpu']])
for method in ['full','mix']:
 mem=Memory(); hits=0
 for a in r*3:
  v,h=mem.run('tenant','acl','snapshot','flan',method,a['i'],lambda:a[method])
  assert v==a[method];hits+=h
 print('synthetic repeats',method,hits)
with open('historical_cost.csv','w') as f:
 w=csv.writer(f);w.writerow(['cached_full','output_multiplier','full_units','mix_units','saving','max_overhead_per_request'])
 for h in [0,.5,.8,1]:
  for c in [1,4,10]:
   b=price(total('tokens0'),total('out0'),h*total('tokens0'),.9,c)
   s=price(total('tokens1'),total('out1'),0,.9,c)
   w.writerow([h,c,b,s,1-s/b,(b-s)/len(r)])

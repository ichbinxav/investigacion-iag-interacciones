exec(open('exact.py').read().split("W,H=options")[0])
import random
rng=random.Random(6712)
full={(r['domain'],int(r['i'])):int(r['full']) for r in csv.DictReader(open('bounds.csv'))}
ids=list(z);rng.shuffle(ids)
allz=z
with gzip.open('crossfit.csv.gz','wt') as f:
 out=csv.writer(f);out.writerow(['domain','i','fold','target','tokens','hit','plan'])
 for fold in range(5):
  test=set(ids[fold::5]);z={k:v for k,v in allz.items() if k not in test}
  W,H=options('wiki'),options('hot')
  for target in [60,61,62,63,64,65]:
   budget=sum(full[k] for k in z)*(100-target)
   best=max((u[1]+v[1],-u[0]-v[0],u,v) for u in W for v in H if (u[0]+v[0])*100<budget)
   print(fold,target,best)
   for k in ids[fold::5]:
    v=allz[k];_,_,l,h,t=best[2 if k[0]=='wiki' else 3]
    out.writerow([*k,fold,target,*(v[l] if v[l][0]-v[h][0]<=t else v[h])])
with gzip.open('crossfit.csv.gz','rt') as f:
 s=list(csv.DictReader(f))
 for t in range(60,66):
  r=[v for v in s if int(v['target'])==t]
  assert len(r)==3205
  print(t,1-sum(int(v['tokens']) for v in r)/sum(full.values()),sum(int(v['hit']) for v in r))

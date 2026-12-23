exec(open('crossover.py').read().split('rows=[]')[0])
import bisect
def options(domain):
 opts=[]
 for low in [-1,0,1,2,3,5,8,10,15,20,25,30,50,100]:
  for high in [r for r in [-1,0,1,2,3,5,8,10,15,20,25,30,50,100] if r>=low]:
   cost=hit=0;buckets={}
   for k,v in z.items():
    if k[0]!=domain:continue
    u,p,_=v[low];n,q,_=v[high];cost+=n;hit+=q
    a=buckets.setdefault(u-n,[0,0]);a[0]+=u-n;a[1]+=p-q
   opts.append((cost,hit,low,high,-999999))
   for cutoff,(diff,gain) in sorted(buckets.items()):
    cost+=diff;hit+=gain;opts.append((cost,hit,low,high,cutoff))
 result=[]
 for r in sorted(opts,key=lambda x:(x[0],-x[1])):
  if not result or r[1]>result[-1][1]:result.append(r)
 print(domain,len(opts),len(result))
 return result
W,H=options('wiki'),options('hot')
P=[];top=-1
for n,c,w,h in sorted((u[0]+v[0],u[1]+v[1],u,v) for u in W for v in H):
 if c<=top:continue
 P.append((n,c,w,h));top=c
P=[v for i,v in enumerate(P) if i+1==len(P) or v[0]!=P[i+1][0]]
with open('optimum.csv','w') as f:
 out=csv.writer(f);out.writerow(['tokens','evidence','saved','wiki','hot'])
 for n,c,w,h in P:out.writerow([n,c,1-n/3713627,w,h])
best=max((c,-n,w,h) for n,c,w,h in P if n*5<3713627*2)
print(best,1+best[1]/3713627)
for goal in [3173,3193]:print(goal,min(r for r in P if r[1]>=goal))
with gzip.open('optimum.csv.gz','wt') as f:
 out=csv.writer(f);out.writerow(['domain','i','tokens','hit','plan'])
 for k,v in z.items():
  _,_,l,h,t=best[2 if k[0]=='wiki' else 3]
  out.writerow([*k,*(v[l] if v[l][0]-v[h][0]<=t else v[h])])

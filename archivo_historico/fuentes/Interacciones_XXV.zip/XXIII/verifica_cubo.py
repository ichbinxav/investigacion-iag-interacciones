import csv
from cubo import robust
rows=[]
for n in range(1,5):
 N=1<<n
 ed=[(i,i|1<<j) for i in range(N) for j in range(n) if not i>>j&1]
 d=[sum((x>>i&1) and not x>>j&1 for i,j in ed) for x in range(1<<N)]
 ends=[sum(1<<i for i in {v for a,b in ed if (x>>a&1) and not (x>>b&1) for v in (a,b)}) for x in range(1<<N)]
 for b in range(max(d)+1):
  cnt=failed=covered=mono=0
  for x,a in enumerate(d):
   if a>b:continue
   cnt+=1;free=sum(1<<i for i in range(N) if d[x^1<<i]>b)
   if not a:
    mono+=1
    pos=[v for v in range(N) if x>>v&1 and not any(w==v and (x>>u&1) for u,w in ed)]
    neg=[u for u in range(N) if not x>>u&1 and not any(v==u and not (x>>w&1) for v,w in ed)]
    cert=robust(n,pos,neg,b);assert set(cert)=={i for i in range(N) if not free>>i&1}
   if a<=b-a+2:
    covered+=1;assert not (free&ends[x])
   m=free;bad=False
   while m:
    if d[x^m]<=b:
     bad=True;assert m&ends[x] and a>b-a+2
    m=(m-1)&free
   failed+=bad
  print(n,b,cnt,covered,failed,flush=True)
  rows.append([n,b,cnt,covered,failed,mono])
with open('exhaustivo.csv','w') as f:
 w=csv.writer(f);w.writerow('n b objetivos cubiertos fallos_local monotona'.split());w.writerows(rows)

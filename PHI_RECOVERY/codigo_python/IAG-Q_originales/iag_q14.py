import iag_q13 as q
import numpy as np,json
rng=np.random.default_rng(7)
# Verify a unique hypothesis on random remaining points; expand to unrestricted truth table on contradiction.
results=[]
for budget in [1,2,4,8,16]:
 detected=0; costs=[]
 for target in q.tests:
  ids=np.arange(len(q.H)); rem=list(range(16)); used=0
  while len(ids)>1:
   c=q.B[ids][:,rem].sum(axis=0);j=rem.pop(int(np.argmax(c*(len(ids)-c))));ids=ids[q.B[ids,j]==bool((int(target)>>j)&1)];used+=1
  pred=int(q.H[ids[0]])
  rng.shuffle(rem)
  for j in rem[:budget]:
   used+=1
   if ((pred^int(target))>>j)&1:
    detected+=1;break
  costs.append(used)
 results.append({'audit_budget':budget,'detected':detected,'mean_queries':float(np.mean(costs))})
print(results);open('/mnt/data/iag_q14_results.json','w').write(json.dumps(results,indent=2))

from certificado import minimum_certificate
from itertools import product,combinations
import json
# Small exhaustive oracle for audit only; production solver consumes one witness at a time.
domain=[x for x in product((0,1),repeat=7) if x[2]==(x[0]^x[1]) and x[5]==(x[3]&x[4])]
funcs=[lambda x:x[0]|x[3]|x[6],lambda x:x[2]^x[5],lambda x:sum(x)>=4,lambda x:(x[0]&x[1])|x[5],lambda x:x[4]]
cases=0;calls=0;maxc=0
for actual in domain:
 for f in funcs:
  target=f(actual)
  alt=[{i for i in range(7) if z[i]!=actual[i]} for z in domain if f(z)!=target]
  def oracle(S):
   for D in alt:
    if not D&S:return D
   return None
  a=minimum_certificate(7,oracle)
  for k in range(8):
   sols=[s for s in combinations(range(7),k) if oracle(set(s)) is None]
   if sols:break
  assert tuple(a['certificate'])==sols[0]
  cases+=1;calls+=a['calls'];maxc=max(maxc,a['calls'])
r=dict(cases=cases,oracle_calls=calls,max_calls=maxc,domain_size=len(domain))
open('certificado.json','w').write(json.dumps(r,indent=2));print(r)

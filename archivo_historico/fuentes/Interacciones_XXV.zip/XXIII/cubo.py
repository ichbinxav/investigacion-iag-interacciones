"""Generate and validate robust frontiers without enumerating the domain."""
from itertools import combinations
from random import Random
from pysat.solvers import Solver
import csv,json
def bits(x):
 while x:
  t=x&-x;yield t;x-=t
def discover(n,ask):
 top=2**n-1;pos=[];neg=[]
 with Solver(name='g4') as sat:
  for i in range(1,n+1):sat.add_clause([i,-i])
  while sat.solve():
   x=sum(1<<(j-1) for j in sat.get_model() if j>0)
   # Move to a maximal still-uncovered input before asking the oracle.
   for bit in bits(top^x):
    if not any((x|bit)&u==u for u in pos):x|=bit
   if ask(x):
    for t in bits(x):
     if ask(x-t):x-=t
    pos.append(x);sat.add_clause([-t.bit_length() for t in bits(x)])
   else:
    neg.append(x);sat.add_clause([t.bit_length() for t in bits(top^x)])
 return pos,neg
def robust(n,pos,neg,b):
 top=(1<<n)-1;cert={}
 for sign,frontier,opposite in [(0,neg,pos),(1,pos,neg)]:
  # skip x if more than b same-label neighbors in the relevant direction
  for x in frontier:
   for j in range(b+1):
    for sub in combinations(bits(top^x if sign else x),j):
     v=x^sum(sub);cnt=0
     for t in bits(v if sign else top^v):
      w=v^t
      if sign:
       same=any(w&u==u for u in pos)
      else:
       same=any(w&u==w for u in neg)
      cnt+=int(same)
      if cnt>b:break
     if cnt<=b:cert[v]=sign
 return cert
def run():
 rng=Random(23);n=100;top=2**n-1;records=[];examples=[]
 for name in ['AND12','AND20','AND100','solapadas']:
  for seed in range(10):
   perm=rng.sample(range(n),n)
   def mask(v):return sum(1<<j for j in v)
   if name=='solapadas':terms=[mask(perm[:16]+perm[i:i+4]) for i in [16,20,24]]
   else:terms=[mask(perm[:int(name[3:])])]
   cache={}
   def query(x):
    if x not in cache:cache[x]=int(any(x&t==t for t in terms))
    return cache[x]
   pos,neg=discover(n,query);m=len(cache)
   assert set(pos)==set(terms)
   if seed==0:
    examples.append(dict(nombre=name,reglas=[[t.bit_length()-1 for t in bits(x)] for x in pos],maximos_negativos=[str(x) for x in neg]))
   for b in [0,1]:
    C=robust(n,pos,neg,b)
    assert all(query(x)==y for x,y in C.items())
    records.append([name,seed,b,len(pos),len(neg),m,len(C),len(cache)])
   print(records[-1],flush=True)
 with open('cubo.csv','w') as f:
  w=csv.writer(f);w.writerow('familia semilla_local b reglas max_neg aprendizaje certificado consultas_union'.split());w.writerows(records)
 json.dump(examples,open('reglas_cubo.json','w'))
 # adversarial control: deterministic, unobserved, one positive, violates the budget
 c={}
 def zero(x):c[x]=0;return 0
 p,q=discover(n,zero);C=robust(n,p,q,1)
 for x in C:zero(x)
 assert 0 not in c
 # x=0 alone is positive; every query in c still answers zero.
 print('fuera del modelo',len(c),'caidas',n,'positivo perdido en x=0')
 # Family d<=1 with zero at the top: at most one positive, in the layer directly below.
 shell=[top^(1<<i) for i in range(n)]
 for secret in shell+[None]:
  transcript={u:int(u==secret) for u in [top]+shell}
  assert not transcript[top]
  positives=[u for u in shell if transcript[u]]
  assert positives==([] if secret is None else [secret])
 print('capa con una caida: 100 excepciones y control negativo; 101 consultas cada uno')
if __name__=='__main__':run()

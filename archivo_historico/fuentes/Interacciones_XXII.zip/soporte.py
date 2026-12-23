from itertools import product
from collections import Counter
import math,random,csv
def support(t,n):
 return frozenset(i for i in range(n) if any(t[x]!=t[x^(1<<i)] for x in range(2**n)))
def verify():
 n=3;N=2**n;tests=0;counts=Counter()
 for a in product([-1,0,1],repeat=N):
  unknown=[i for i,x in enumerate(a) if x==-1]
  for e in [0,1,2]:
   possible=set()
   for g,r in funcs:
    if sum(x!=v and v>=0 for x,v in zip(g,a))<=e:possible.add(r)
   required=set.intersection(*map(set,possible))
   w={i for i in range(n) if sum(a[x]*a[x^(1<<i)]==0 and a[x]+a[x^(1<<i)]==1 for x in range(N))//2>e}
   assert required==w
   if e==0:assert (len(possible)==1)==(not unknown or len(w)==n)
   tests+=1
  counts[len(unknown)]+=1
 print('partial tables',sum(counts.values()),'tests',tests)
def learn(f,n,seed):
 rng=random.Random(seed);seen=0;calls=0;witness=[];cache={}
 def query(x):
  nonlocal calls
  if x not in cache:cache[x]=f(x);calls+=1
  return cache[x]
 for j in range(n+1):
  trials=math.ceil(math.log(.05/((j+1)*(j+2)))/math.log(.99))
  for _ in range(trials):
   a=rng.getrandbits(n);b=(a&seen)|(rng.getrandbits(n)&~seen)
   if query(a)==query(b):continue
   while (a^b).bit_count()>1:
    d=a^b;mask=0
    for _ in range(d.bit_count()//2):
     bit=d&-d;mask|=bit;d-=bit
    m=a^mask
    if query(m)==query(a):a=m
    else:b=m
   assert not (seen&(a^b));seen|=a^b;witness.append((a,b));break
  else:return seen,calls,witness
if __name__=='__main__':
 n=100;rows=[];rng=random.Random(222)
 for k in [4,8,12,20]:
  for mode in ['paridad','mixta','excepcion']:
   for seed in range(100):
    ids=rng.sample(range(n),k);target=sum(1<<j for j in ids)
    def f(x):
     h=(x&target).bit_count()
     if mode=='paridad':return h%2
     if mode=='mixta':return int(h%3==1)
     return int(h==k)
    s,c,w=learn(f,n,seed)
    assert s&~target==0 and all(f(a)!=f(b) and (a^b).bit_count()==1 for a,b in w)
    rows.append([mode,k,seed,c,s.bit_count(),int(s==target)])
   print(mode,k,sum(a[-1] for a in rows[-100:]),sum(a[3] for a in rows[-100:])/100,flush=True)
 with open('simulacion.csv','w') as o:
  writer=csv.writer(o);writer.writerow(['sistema','k','seed','consultas','identificadas','exacto']);writer.writerows(rows)
 funcs=[(g,support(g,3)) for g in product([0,1],repeat=8)]
 verify()

import random, json, time
from collections import Counter
# Discover reusable subtrees from solved programs, without named primitives.
def nodes(t):
 if isinstance(t,int): return []
 return [t]+nodes(t[1])+nodes(t[2])
def size(t): return 1 if isinstance(t,int) else 1+size(t[1])+size(t[2])
def ev(t,x):
 if isinstance(t,int): return (x>>t)&1
 a,b=ev(t[1],x),ev(t[2],x)
 return {'and':a&b,'xor':a^b,'or':a|b}[t[0]]
def rewrite(t,p):
 if t==p:return ('macro',)
 if isinstance(t,int):return t
 return (t[0],rewrite(t[1],p),rewrite(t[2],p))
def sz(t):return 1 if isinstance(t,int) or len(t)==1 else 1+sz(t[1])+sz(t[2])
r=random.Random(26)
p=('xor',('and',0,1),('or',2,3))
def task():return (r.choice(['and','xor','or']),p,r.randrange(4))
train=[task() for _ in range(100)]; test=[task() for _ in range(100)]
t=time.perf_counter(); counts=Counter(s for tree in train for s in nodes(tree)); candidate=max(counts,key=lambda s:sum(size(t)-sz(rewrite(t,s)) for t in train)-size(s)); elapsed=time.perf_counter()-t
# Expand the macro to verify exact semantics.
def expand(t):
 if isinstance(t,int):return t
 if t==('macro',):return candidate
 return (t[0],expand(t[1]),expand(t[2]))
rew=[rewrite(t,candidate) for t in test]
errors=sum(ev(a,x)!=ev(expand(b),x) for a,b in zip(test,rew) for x in range(16))
# Negative control: independent random trees without planted shared structure.
def tree(d):return r.randrange(4) if not d else (r.choice(['and','or','xor']),tree(d-1),tree(d-1))
control=[tree(2) for _ in range(100)]
res=dict(candidate=str(candidate),test_nodes_before=sum(map(size,test)),test_nodes_after=sum(map(sz,rew))+size(candidate),errors=errors,checks=1600,discovery_seconds=elapsed,control_nodes_before=sum(map(size,control)),control_nodes_after=sum(sz(rewrite(t,candidate)) for t in control)+size(candidate))
print(json.dumps(res,indent=2));open('/mnt/data/iag_q26_results.json','w').write(json.dumps(res,indent=2))

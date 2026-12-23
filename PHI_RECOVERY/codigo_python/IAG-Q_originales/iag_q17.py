import itertools as it, random, json
from pathlib import Path
X=list(it.product(range(2),repeat=3))
P=list(it.permutations(range(3)))
def canon(f):
 return min(tuple(f[X.index(tuple(x[i]^b[i] for i in p))]^o for x in X) for p in P for b in X for o in range(2))
classes={}
for f in it.product(range(2),repeat=8): classes.setdefault(canon(f),[]).append(f)
r=random.Random(42); tasks=list(it.product(range(2),repeat=8));r.shuffle(tasks)
mem={}; hits=0; errors=0
for f in tasks:
 c=canon(f); hits+=c in mem;mem.setdefault(c,f)
 errors+=canon(mem[c])!=c
assert not errors
out={'tasks':len(tasks),'classes':len(classes),'reuse_hits':hits,'errors':errors,'class_sizes':sorted(map(len,classes.values()))}
print(json.dumps(out));Path(__file__).with_name('iag_q17_results.json').write_text(json.dumps(out,indent=2))

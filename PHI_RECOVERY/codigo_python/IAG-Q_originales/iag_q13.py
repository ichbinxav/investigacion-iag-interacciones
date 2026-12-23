import numpy as np, json
from itertools import product
# Boolean functions on 4 inputs, represented as 16-bit truth tables.
X=np.array(list(product([0,1],repeat=4)))
mask=65535
atoms=[sum(int(v)<<i for i,v in enumerate(X[:,j])) for j in range(4)]
# Enumerate minimum expression tree cost, with bounded grammar.
levels=[{}, {0:'0',mask:'1',**{v:f'x{j}' for j,v in enumerate(atoms)}}]
known=dict(levels[1])
for cost in range(2,8):
    new={}
    for a,s in levels[cost-1].items():
        if a^mask not in known:new[a^mask]=f'~({s})'
    for l in range(1,cost-1):
        r=cost-1-l
        for a,s in levels[l].items():
            for b,t in levels[r].items():
                for op,v in [('^',a^b),('&',a&b),('|',a|b)]:
                    if v not in known:new.setdefault(v,f'({s}{op}{t})')
    levels.append(new);known.update(new)
H=np.array(list(known),dtype=np.uint32)
B=((H[:,None]>>np.arange(16))&1).astype(bool)
rng=np.random.default_rng(42)
def run(target,adaptive):
    ids=np.arange(len(H)); remaining=list(range(16)); q=0
    while len(ids)>1:
        if adaptive:
            counts=B[ids][:,remaining].sum(axis=0); j=remaining[int(np.argmax(counts*(len(ids)-counts))) ]
        else:j=remaining[0]
        remaining.remove(j);ids=ids[B[ids,j]==bool((int(target)>>j)&1)];q+=1
    assert len(ids)==1 and H[ids[0]]==target
    return q
A=[];F=[]
for target in H:
    A.append(run(target,True));F.append(run(target,False))
# Out of grammar: parity of all four requires cost 7 and is included; choose absent truth tables.
unknown=np.array([v for v in range(65536) if v not in known]); tests=rng.choice(unknown,100,replace=False)
false_cert=0
for target in tests:
    ids=np.arange(len(H)); remaining=list(range(16))
    while len(ids)>1:
        counts=B[ids][:,remaining].sum(axis=0);j=remaining.pop(int(np.argmax(counts*(len(ids)-counts))))
        ids=ids[B[ids,j]==bool((int(target)>>j)&1)]
    false_cert+=len(ids)==1
out={'hypotheses':len(H),'levels':[len(x) for x in levels], 'adaptive_mean':float(np.mean(A)), 'fixed_mean':float(np.mean(F)), 'adaptive_max':max(A),'fixed_max':max(F),'out_of_grammar_false_certificates':false_cert,'out_of_grammar_tests':100}
print(json.dumps(out,indent=2));open('/mnt/data/iag_q13_results.json','w').write(json.dumps(out,indent=2))

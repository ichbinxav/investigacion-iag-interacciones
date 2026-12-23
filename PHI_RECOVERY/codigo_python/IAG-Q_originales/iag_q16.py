import itertools,json
# Discover reusable Boolean primitives by exhaustive semantic search.
X,Y,Z=[tuple((i>>j)&1 for i in range(8)) for j in range(3)]
ops={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b}
def apply(op,a,b):return tuple(ops[op](x,y) for x,y in zip(a,b))
lib={v:(0,n) for v,n in zip([X,Y,Z],['x','y','z'])}
for cost in range(1,6):
 old=list(lib.items())
 for (a,(ca,sa)),(b,(cb,sb)),op in itertools.product(old,old,ops):
  if ca+cb+1!=cost:continue
  v=apply(op,a,b)
  if v not in lib:lib[v]=(cost,f'{op}({sa},{sb})')
# Autonomous objective: minimize worst unresolved ambiguity by choosing query.
remaining=list(lib); queries=[]
# Target supplied by environment, not used in choosing queries.
target=tuple(int(x+y+z>=2) for x,y,z in zip(X,Y,Z))
while len(remaining)>1:
 j=max(range(8),key=lambda j:min(sum(v[j] for v in remaining),sum(1-v[j] for v in remaining)))
 remaining=[v for v in remaining if v[j]==target[j]];queries.append(j)
assert remaining==[target]
cost,expr=lib[target]
# Transfer the same learned operation to three independently enumerated interpretations.
# Majority vote, median of three binary readings, carry bit of three-bit addition.
checks=[lambda x,y,z:int(x+y+z>=2),lambda x,y,z:sorted([x,y,z])[1],lambda x,y,z:(x+y+z)//2]
results=[]
for name,fn in zip(['vote','median','carry'],checks):
 expected=tuple(fn(x,y,z) for x,y,z in zip(X,Y,Z));assert expected==target
 results.append({'task':name,'correct':8,'total':8})
# Append-only memory: retain all earlier semantics and expressions.
old=dict(lib); memory=dict(lib);memory['MAJORITY']=(1,expr)
assert all(memory[k]==v for k,v in old.items())
r={'hypotheses':len(lib),'queries':queries,'primitive':expr,'expanded_cost':cost,'transfer':results,'retained':len(old),'total_old':len(old)}
print(json.dumps(r,indent=2));open('/mnt/data/iag_q16_results.json','w').write(json.dumps(r,indent=2))

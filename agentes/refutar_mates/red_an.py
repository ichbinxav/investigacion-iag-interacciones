import json,glob,collections,gzip,itertools as it
R=[o for a in sorted(glob.glob('red6_*.json')) for o in json.load(open(a)) if o['falla']]
L=[json.loads(l) for l in gzip.open('../redondeo/clases6.jsonl.gz')]
T=[[sum(1<<p[i] for i in range(6) if q>>i&1) for q in range(64)] for p in it.permutations(range(6))]
def orb(Q):return len({frozenset(t[q] for q in Q) for t in T})
print('fallos',len(R),'conexas',sum(o['conexa'] for o in R),'exceso max',max(max(o['ex']) for o in R),'etiquetadas',sum(orb(o['Q']) for o in R))
print(collections.Counter(o['rho'] for o in R))
for k,v in collections.Counter((o['rho'],''.join(map(str,o['ex']))) for o in R).items():print(v,*k)
# orbitas totales (contra A006126: 7785062, A006602: 16143) y formas canonicas distintas
c=set();s=0
for l in L:
    O={frozenset(t[q] for q in l['Q']) for t in T};s+=len(O);c.add(min(tuple(sorted(x)) for x in O))
print('clases',len(c),'suma',s)
# criterio min/max sobre TODAS las clases
def leq(A,B):
    return any(all(any(t[a]&b==t[a] for b in B) for a in A) for t in T)
F6=json.load(open('../redondeo/fallos6.json'));m=lambda s:[sum(1<<int(c)-1 for c in q) for q in s.split()]
mi=[(f['p'],f['q'],m(f['Q'])) for f in F6 if f['minima']];ma=[(f['p'],f['q'],m(f['Q'])) for f in F6 if f['maxima']];print('min',len(mi),'max',len(ma))
fk={o['k'] for o in R};mal=0;dentro=0
for k,l in enumerate(L):
    d=any(p==l['p'] and q==l['q'] and leq(M,l['Q']) for p,q,M in mi) and any(p==l['p'] and q==l['q'] and leq(l['Q'],M) for p,q,M in ma)
    dentro+=d;mal+=d!=(k in fk)
print('criterio: dentro',dentro,'discrepancias',mal)

"""Stand-alone certificate audit with Python integers and the standard library only.
No NumPy, FLINT or imports from the search program. All admitted completions are listed.
"""
from pathlib import Path
from math import comb
from itertools import combinations
import csv,json
p=Path(__file__).parent
out=p/'resultados'
def read(tag):
 with open(p/'datos'/f'cov_{tag}.csv',encoding='utf-8') as f:return [list(map(int,r)) for r in csv.reader(f)]
D={h:read(h) for h in ['train','test','cal']}
V=range(64);M=D['train'];Z={k:sum(map(sum,B)) for k,B in D.items()};tot=Z['train']
assert all(B[i][j]==B[j][i]>=0 for B in D.values() for i in V for j in V)
def mass(B,A):return sum(B[i][j] for i in A for j in A)
def check(k,info):
 order=[i-1 for i in info['order']]
 assert sorted(order)==list(V)
 covered=0;good=[];tree={};prefixes=0
 with open(out/f'certificado_{k}.csv',encoding='utf-8') as f:
    for row in csv.DictReader(f):
        r,h,mask,yes,bd,count=map(int,row.values())
        dropped={i for i in V if mask>>i&1}
        assert dropped<=set(order[:r]) and len(dropped)+h==64-k and 0<=h<=64-r
        branch=tree
        for i in order[:r]:
            assert 'end' not in branch
            branch=branch.setdefault(int(i in dropped),{})
        assert not branch
        branch['end']=1;prefixes+=1
        tail=order[r:]
        assert count==comb(len(tail),h)
        covered+=count
        retained=set(V)-dropped
        if not yes:
            base=tot-mass(M,retained)
            if h and base*20<=tot:
                # Discount the most expensive h-1 possible partners for every vertex.
                vals=[]
                for i in tail:
                    inc=sum(M[i][j]+M[j][i] for j in retained)-M[i][i]
                    deduction=sum(sorted((M[i][j] for j in tail if j!=i),reverse=True)[:h-1])
                    vals.append(inc-deduction)
                base+=sum(sorted(vals)[:h])
            assert base==bd and base*20>tot
        else:
            assert bd*20<=tot
            for extra in combinations(tail,h):
                A=sorted(retained-set(extra))
                actual=mass(M,A)
                assert len(A)==k and (tot-actual)*20<=tot
                good.append(A)
 assert covered==comb(64,k)==info['total']
 assert len(good)==info['valid'] and len(good)==len(set(map(tuple,good)))
 def ren(a):return sorted(i+1 for i in a)
 assert (ren(set.intersection(*map(set,good))) if good else None)==info['core']
 assert ren(set().union(*map(set,good)))==info['possible']
 if good:assert [i-1 for i in info['example']] in good
 print('verified',k,covered,len(good),prefixes,flush=True)
 counts={h:0 for h in D}
 with open(out/f'selecciones_{k}.csv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f);w.writerow(['indices_desde_uno','train','test','cal'])
    for A in good:
        masses=[mass(B,A) for B in D.values()]
        for h,x in zip(D,masses):counts[h]+=int(20*x>=19*Z[h])
        w.writerow([','.join(map(str,ren(A)))]+[x/Z[h] for h,x in zip(D,masses)])
 if good:
    A=[i-1 for i in info['example']]
    for h in D:assert mass(D[h],A)==info['scores'][h]['numerator']
 return dict(pieces=k,terminal_nodes=prefixes,total=covered,valid=len(good),surviving=counts)
if __name__=='__main__':
 results=json.loads((out/'digitos.json').read_text())
 assert results['unbudgeted']==[i+1 for i in V if 20*(2*sum(M[i])-M[i][i])>tot]
 report=[check(k,results[str(k)]) for k in [40,41,42]]
 (out/'verificacion.json').write_text(json.dumps(report,indent=2))
 print(report)

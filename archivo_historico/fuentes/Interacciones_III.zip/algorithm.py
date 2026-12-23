"""An exact fixed-size recovery and search algorithm for known degree and known order totals.
The oracle is queried on a recursively generated interpolation design, never on a full list.
Arithmetic uses FLINT rationals. Worst-case search after measurement may be exponential.
"""
import csv,itertools,random,time,json
from math import comb
from fractions import Fraction as F
from pathlib import Path
from flint import fmpq,fmpq_mat,fmpz_mat
from functools import lru_cache
out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
C=itertools.combinations
def design(n,k,r):
    assert 0<=r<=min(k,n-k)
    if r==0:yield tuple(range(k))
    elif r==min(k,n-k):yield from C(range(n),k)
    else:
        yield from design(n-1,k,r)
        for A in design(n-1,k-1,r-1):yield A+(n-1,)
def rat(x):
    if isinstance(x,fmpq):return F(int(x.numerator),int(x.denominator))
    return F(x)
@lru_cache(maxsize=12)
def basis(n,k,d):
    r=min(d,k,n-k)
    mon=list(C(range(n),r))
    terms=[frozenset(A) for A in mon];p=len(terms)
    rows=list(design(n,k,r))
    B=[[int(T.issubset(X)) for T in terms] for X in map(frozenset,rows)]
    # Replace one evaluation by the mean over the layer. The corresponding
    # coefficient of the integration formula must be nonzero.
    inverse=fmpz_mat(B).inv()
    coeff=[sum(inverse[i,j] for i in range(p)) for j in range(p)]
    drop=max(range(p),key=lambda j:abs(coeff[j]))
    assert coeff[drop]!=0
    return mon,rows,inverse,coeff,drop
def reconstruct(n,k,d,totals,oracle):
    """totals[l] is the sum of all order-l coefficients. Inputs can be integer masses."""
    assert all(1<=t<=d for t in totals)
    r=min(d,k,n-k)
    mon,rows,inv,coeff,drop=basis(n,k,d)
    mean=sum(F(total)*F(comb(k,t),comb(n,t)) for t,total in totals.items() if t<=k)
    coefficientsum=mean*F(comb(n,r),comb(k,r))
    ans=[]
    for j,S in enumerate(rows):
        ans.append(rat(oracle(frozenset(S))) if j!=drop else F(0))
    ans[drop]=(coefficientsum-sum(rat(c)*a for c,a in zip(coeff,ans)))/rat(coeff[drop])
    y=fmpq_mat([[fmpq(z.numerator,z.denominator)] for z in ans])
    sol=inv*y
    return {frozenset(A):rat(sol[i,0]) for i,A in enumerate(mon)}
def classify(n,k,coef,threshold):
    """All admissible k-subsets are counted. The intersection is returned exactly."""
    r=len(next(iter(coef)))
    assert all(len(T)==r for T in coef)
    priority=sorted(range(n),key=lambda j:-sum(v for T,v in coef.items() if j in T))
    if r==2:
        minima={i:min(v for T,v in coef.items() if i in T) for i in range(n)}
        floor=min(minima.values())/2
        potentials={i:minima[i]-floor for i in range(n)}
        residual={T:c-sum(potentials[i] for i in T) for T,c in coef.items()}
    stats=dict(nodes=0,passed=0,failed=0,leaves=0,valid=0,excluded=0)
    possible=set(range(n));example=[None]
    def visit(A,B):
        stats['nodes']+=1
        left=k-len(A)
        count=comb(len(B),left)
        if count==1:stats['leaves']+=1
        pool=A|B
        bins=[[] for _ in range(r+1)]
        for T,c in coef.items():
            if T<=pool:bins[len(T-A)].append(c)
        low=high=F(0)
        for h,vals in enumerate(bins):
            take=comb(left,h)*comb(len(A),r-h)
            if take:
                assert take<=len(vals)
                vs=sorted(vals)
                low+=sum(vs[:take]);high+=sum(vs[-take:])
        # A second valid bound after splitting off an additive part of a pair score.
        if r==2:
            vals=sorted(potentials[i] for i in B)
            base=sum(potentials[i] for i in A)
            below=(k-1)*(base+sum(vals[:left]))
            above=(k-1)*(base+(sum(vals[-left:]) if left else 0))
            allpairs=sorted(v for T,v in residual.items() if T<=pool)
            num=comb(k,2)
            below+=sum(allpairs[:num]);above+=sum(allpairs[-num:])
            low=max(low,below);high=min(high,above)
            assert low<=high
        if low>=threshold:
            stats['passed']+=1
            stats['valid']+=count
            possible.intersection_update(pool if left==len(B) else A)
            if example[0] is None:example[0]=sorted(A|set(sorted(B)[:left]))
        elif high<threshold:
            stats['failed']+=1
            stats['excluded']+=count
        else:
            assert count>1
            j=next(j for j in priority if j in B)
            visit(A|{j},B-{j})
            visit(A,B-{j})
    visit(set(),set(range(n)))
    assert stats['valid']+stats['excluded']==comb(n,k)
    return dict(**stats,core=sorted(possible) if stats['valid'] else None,example=example[0])
def evaluate(c,S):
    return sum(v for A,v in c.items() if A<=S)
def experiment(n,k,w,tau,name,full=False):
    totals={l:sum(w[A] for A in w if len(A)==l) for l in sorted(set(map(len,w)))}
    total=sum(totals.values());queries=[]
    def oracle(S):
        y=evaluate(w,S);queries.append([','.join(str(i+1) for i in sorted(S)),int(y)])
        return y
    threshold=tau*total
    coeff=reconstruct(n,k,max(totals),totals,oracle)
    assert len(queries)==len(set(a for a,b in queries))==comb(n,min(max(totals),k,n-k))-1
    # Explicit interpolation identity, checked whenever degree <= k and <= n-k.
    r=min(max(totals),k,n-k)
    if max(totals)==r:
        for B,c in coeff.items():
            assert c==sum(F(v,comb(k-len(A),r-len(A))) for A,v in w.items() if A<=B)
    summary=classify(n,k,coeff,threshold)
    if full:
        brute=[]
        for S in map(frozenset,C(range(n),k)):
            x=evaluate(w,S)
            assert evaluate(coeff,S)==x
            if x>=threshold:brute.append(set(S))
        assert summary['core']==(sorted(set.intersection(*brute)) if brute else None)
        assert summary['valid']==len(brute)
    if name:
        for key in ['core','example']:
            if summary[key] is not None:summary[key]=[i+1 for i in summary[key]]
        with open(out/(name+'_consultas.csv'),'w',encoding='utf-8',newline='') as f:
            q=csv.writer(f);q.writerow(['indices_desde_uno','masa_observada']);q.writerows(queries)
        with open(out/(name+'_coeficientes.csv'),'w',encoding='utf-8',newline='') as f:
            q=csv.writer(f);q.writerow(['indices_desde_uno','coeficiente']);q.writerows([(','.join(str(i+1) for i in sorted(A)),str(c)) for A,c in coeff.items()])
    return dict(n=n,k=k,orders=totals,combinations=comb(n,k),threshold=str(tau),queries=len(queries),**summary)
def small():
    rng=random.Random(714);count=0;rows=[]
    for n in range(3,10):
        for k in range(1,n):
            for d in range(1,min(4,n)+1):
                w={frozenset(T):rng.randrange(1,101) for u in range(1,d+1) for T in C(range(n),u)}
                vals=sorted(evaluate(w,frozenset(X)) for X in C(range(n),k))
                tau=F(vals[rng.randrange(len(vals))],sum(w.values()))
                rows.append(experiment(n,k,w,tau,None,True));count+=1
    (out/'validacion_algoritmo.json').write_text(json.dumps(rows,indent=2))
    print('Exact search checks',count,flush=True)
def main():
    small()
    n=30;k=15
    rng=random.Random(20261221)
    # The first heavy variable is indispensable without a budget. Two more are forced by the cap.
    strong={3,12,25}
    w={frozenset([i]):(88000 if i==3 else 2300 if i in strong else rng.randint(200,210)) for i in range(n)}
    w.update({frozenset(A):rng.randint(1,5) for A in C(range(n),2)})
    X=experiment(n,k,w,F(95,100),'caso30')
    assert 15*210+X['orders'][2] <= sum(w.values())/20 < 2300+14*200
    X['unbudgeted']=[j+1 for j in range(n) if 20*sum(w[T] for T in w if j in T)>sum(w.values())]
    assert X['unbudgeted']==[4]
    assert X['core']==[4,13,26] and X['valid']==comb(27,12)
    (out/'caso30.json').write_text(json.dumps(X,indent=2))
    print(X,flush=True)
    (out/'caso30_pesos.csv').write_text('i,j,peso\n'+''.join(str(min(A)+1)+','+(str(max(A)+1) if len(A)>1 else '')+','+str(v)+'\n' for A,v in w.items()))
    # In a second example there is no individually indispensable variable.
    rng2=random.Random(44)
    strong2=set(rng2.sample(range(30),20))
    z={frozenset([i]):(4850 if i in strong2 else 180) for i in range(n)}
    z.update({frozenset(A):rng2.randint(1,3) for A in C(range(n),2)})
    Y=experiment(n,20,z,F(95,100),'caso20de30')
    Y['unbudgeted']=[j+1 for j in range(n) if 20*sum(z[T] for T in z if j in T)>sum(z.values())]
    assert Y['unbudgeted']==[] and Y['valid']==1 and Y['core']==sorted(i+1 for i in strong2)
    assert 10*180+Y['orders'][2]<=sum(z.values())/20<4850+9*180
    (out/'caso20de30.json').write_text(json.dumps(Y,indent=2))
    print(Y,flush=True)
    # Variable weights with no privileged triple. The benchmark checks the whole layer afterward.
    n=14;k=6
    w={frozenset(A):rng.randint(1,80) for l in [1,2,3] for A in C(range(n),l)}
    tau=F(41,500)
    Y=experiment(n,k,w,tau,'caso14',True)
    (out/'caso14.json').write_text(json.dumps(Y,indent=2))
    print(Y,flush=True)
if __name__=='__main__':main()

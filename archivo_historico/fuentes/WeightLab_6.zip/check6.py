"""Small deterministic tests for Teoria6.md. Standard library only, Python 3.10+.

This is a finite-menu toy verification. No language model results are simulated.
"""
from itertools import product
from math import exp, fsum, isclose, log, log1p
from random import Random

def avg(xs):
    a = list(xs)
    return fsum(a)/len(a)

def softmax(x):
    m = max(x)
    w = [exp(v-m) for v in x]
    s = fsum(w)
    return [v/s for v in w]

def kl(p, q):
    return fsum(u*log(u/v) for u, v in zip(p, q))

def value(costs, a):
    return sum(row[j] for row, j in zip(costs, a))

def solve(scores, costs, budget):
    """Multiple-choice knapsack, one choice per group, <= budget, sparse DP."""
    dp = {0:(0.,())}
    for scores_g, costs_g in zip(scores, costs):
        nxt = {}
        for used, (score, prefix) in dp.items():
            for j, (s,c) in enumerate(zip(scores_g, costs_g)):
                k = used+c
                if k <= budget:
                    v = (score+s,prefix+(j,))
                    if k not in nxt or v < nxt[k]:
                        nxt[k] = v
        dp = nxt
    if not dp:
        raise ValueError("infeasible")
    return min(dp.values())

def envelope(stats, costs, kind, pivot=None):
    """Return constant and scores for the requested additive upper or lower bound."""
    n = len(stats)
    mat = [[0. for c in row] for row in costs]
    base = 0.
    for z, h, mass in stats:
        L = fsum(map(min,z))
        U = fsum(map(max,z))
        if kind == "chain":
            # Decompose each option's partition sum into a prefix of positive jumps.
            order = [sorted(set(row)) for row in z]
            jumps=[]
            for g, grid in enumerate(order):
                for i in range(1,len(grid)):
                    jumps.append((grid[i]>z[g][pivot[g]], g, i, grid[i]-grid[i-1]))
            running=L
            levels=[{grid[0]:0.} for grid in order]
            for _,g,i,d in sorted(jumps):
                grid=order[g]
                levels[g][grid[i]]=levels[g][grid[i-1]]+log1p(d/running)
                running+=d
            base+=log(L)/n
        elif kind != "conditional":
            if kind in ("secant","parallel"):
                s=log1p((U-L)/L)/(U-L) if U>L else 1/L
            elif kind == "tangent":
                s=1/value(z,pivot)
            elif kind == "unit":
                s=1.
            else:
                raise ValueError(kind)
            base+=(log(L)-s*L if kind=="secant" else -log(s)-1)/n
        for g, row in enumerate(z):
            for j,v in enumerate(row):
                if kind=="chain":
                    term=levels[g][v]
                elif kind=="conditional":
                    term=mass[g]*log(v/mass[g])
                else:
                    term=s*v
                mat[g][j]+=(term-h[g][j])/n
    return base,mat

def trial(seed, constant=False):
    rng=Random(seed)
    G,J,T=5,3,7
    V=3*G
    costs=[[2, rng.randint(3,5), rng.randint(6,9)] for _ in range(G)]
    budget=10+rng.randint(1,21)
    # Disjoint three-token blocks. The student logits are arbitrary finite
    # candidate outputs at the same fixed contexts for every assignment.
    stats=[]
    raw=[]
    for _ in range(T):
        x=[rng.gauss(0,1.3) for _ in range(V)]
        p=softmax(x)
        zs,hs,masses,ys=[],[],[],[]
        for g in range(G):
            inds=range(3*g,3*g+3)
            opts=[[x[i]+rng.gauss(0,sd) for i in inds] for sd in (0.95,0.5,0.18)]
            if constant or g==0:
                opts=[opts[0]]*J
            ys.append(opts)
            zs.append([fsum(p[i]*exp(y-x[i]) for i,y in zip(inds,o)) for o in opts])
            hs.append([fsum(p[i]*(y-x[i]) for i,y in zip(inds,o)) for o in opts])
            masses.append(fsum(p[i] for i in inds))
        stats.append((zs,hs,masses))
        raw.append((p,ys))

    def F(a):
        return avg(log(value(z,a))-value(h,a) for z,h,mass in stats)
    def direct(a):
        return avg(kl(p,softmax([y for g,j in enumerate(a) for y in ys[g][j]]))
                   for p,ys in raw)
    all_a=[a for a in product(range(J),repeat=G) if value(costs,a)<=budget]
    fs={a:F(a) for a in all_a}
    opt=min(fs.values())
    tol=3e-12
    raw_err=max(abs(direct(a)-fs[a]) for a in all_a)
    assert raw_err<tol
    def check(kind,upper=False,pivot=None):
        k,A=envelope(stats,costs,kind,pivot)
        scores={a:k+value(A,a) for a in all_a}
        d,a=solve(A,costs,budget)
        assert abs(k+d-min(scores.values()))<tol
        assert abs(k+d-scores[a])<tol
        sign=1 if upper else -1
        assert min(sign*(scores[v]-fs[v]) for v in all_a)>-tol
        if pivot is not None:
            assert abs(scores[pivot]-fs[pivot])<tol
        return k+d,a

    lb,a=check("secant")
    ub,b=check("parallel",True)
    check("unit",True)
    lb2,_=check("conditional")
    eps=avg(log(fsum(map(max,z))/fsum(map(min,z)))**2/8 for z,h,m in stats)
    assert lb-tol<=opt<=fs[a]+tol and fs[a]<=ub+tol and ub-lb<=eps+tol
    first=fs[a]
    best_lower=max(0.,lb,lb2)
    for it in range(len(all_a)+1):
        weak,_=check("chain",False,a)
        best_lower=max(weak,best_lower)
        bound,b=check("tangent",True,a)
        assert fs[b]<=bound+tol and bound<=fs[a]+tol
        if fs[b]>=fs[a]-tol:
            break
        a=b
    else:
        raise AssertionError("strict descent failed")
    assert best_lower<=opt+tol
    assert fs[a]-opt<=fs[a]-best_lower+tol
    return dict(seed=seed,feasible=len(fs),oracle=opt,parallel=first,refined=fs[a],
                certificate=fs[a]-best_lower,guarantee=ub-lb,coarse=eps,
                direct_error=raw_err,refinements=it)

if __name__=="__main__":
    rs=[trial(i) for i in range(100)]+[trial(100,constant=True)]
    print("Toy instances:",len(rs),"feasible assignments:",sum(r["feasible"] for r in rs))
    print("Maximum disagreement with direct softmax KL:",max(r["direct_error"] for r in rs))
    print("Parallel global minima:",sum(abs(r["parallel"]-r["oracle"])<3e-12 for r in rs))
    print("Refined global minima:",sum(abs(r["refined"]-r["oracle"])<3e-12 for r in rs))
    print("Gaps certified <3e-12:",sum(r["certificate"]<3e-12 for r in rs))
    print("Largest observed remaining suboptimality:",max(r["refined"]-r["oracle"] for r in rs))
    print("Example where local refinement leaves an error:")
    print(max(rs,key=lambda r:r["refined"]-r["oracle"]))

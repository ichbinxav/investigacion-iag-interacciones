import itertools,random,time
from math import comb
t0=time.time()
# ---- model-level definitions (no coding theory) ----
def states(N):
    S=[tuple([0]*N)]
    for i in range(N):
        for s in(1,-1):
            v=[0]*N; v[i]=s; S.append(tuple(v))
    return S
def feasible(y,out,f,eps): return sum(abs(a-b)>eps for a,b in zip(y,out))<=f
def outs(rows,N): return [tuple(sum(a*b for a,b in zip(r,s)) for r in rows) for s in states(N)]
def ambiguous(rows,N,f,eps):
    O=outs(rows,N)
    for y in itertools.product((-1,-.5,0,.5,1),repeat=len(rows)):
        if sum(feasible(y,o,f,eps) for o in O)>1: return True
    return False
def pair_ok(rows,N,f):
    O=outs(rows,N)
    return all(sum(a!=b for a,b in zip(u,v))>=2*f+1 for u,v in itertools.combinations(O,2))
# 1) validate the pairwise criterion against explicit adversary on y grid
random.seed(1);c=0;pos=0;bad=0
for N,f,n in [(2,1,3),(2,1,4),(3,1,3),(3,1,4)]:
    for rows in itertools.combinations_with_replacement(list(itertools.product((0,1),repeat=N)),n):
        a=ambiguous(rows,N,f,.49);b=pair_ok(rows,N,f);c+=1;pos+=b;bad+=(a==b)
for N,n in [(2,5),(3,6),(4,6)]:
    k=0
    while k<8:
        rows=[tuple(random.randint(0,1) for _ in range(N)) for _ in range(n)]
        b=pair_ok(rows,N,1)
        if k%2==0 and not b: continue
        k+=1;a=ambiguous(rows,N,1,.49);c+=1;pos+=b;bad+=(a==b)
print('criterion vs adversary grid: matrices',c,'valid',pos,'mismatch',bad,round(time.time()-t0,1))
# 2) exhaustive min n using sign-aware state conditions, columns as ints, repeated rows allowed
pc=lambda x:bin(x).count('1')
def exists(N,n,d):
    cand=[c for c in range(2**n) if pc(c)>=d]           # 0 vs +-e_i ; e_i vs -e_i
    ok=lambda a,b: pc(a^b)>=d and pc(a|b)>=d            # e_i vs e_j ; e_i vs -e_j
    def rec(ch,cs):
        if len(ch)==N: return ch
        if len(ch)+len(cs)<N: return None
        for i,c in enumerate(cs):
            r=rec(ch+[c],[x for x in cs[i+1:] if ok(c,x)])
            if r: return r
    return rec([],cand)
def A(n,d): # exact max code containing 0
    best=1
    N=1
    while exists(N,n,d): N+=1
    return N
for f,Ns in((1,range(1,8)),(2,range(1,4))):
    d=2*f+1
    for N in Ns:
        n=1
        while not (r:=exists(N,n,d)): n+=1
        print('f',f,'N',N,'min n',n,'cols',[format(c,f'0{n}b') for c in r])
print('A(n,3) n=3..6',[A(n,3) for n in range(3,7)],'A(n,5) n=5..8',[A(n,5) for n in range(5,9)],round(time.time()-t0,1))
# eps>=0.5 breaks
print('eps .5 ambiguous N=2 n=5 best design:',ambiguous([(1,0),(1,0),(1,1),(0,1),(0,1)],2,1,.5),' eps .49:',ambiguous([(1,0),(1,0),(1,1),(0,1),(0,1)],2,1,.49))
# H: detection: every binary design with n<2f+1 fails; all-ones with n=2f+1 works
def det_ok(rows,N,f,eps):
    O=outs(rows,N)
    return not any(feasible(y,O[0],f,eps) and any(feasible(y,o,f,eps) for o in O[1:]) for y in itertools.product((-1,-.5,0,.5,1),repeat=len(rows)))
for N,f in((2,1),(3,1),(2,2)):
    R=list(itertools.product((0,1),repeat=N))
    print('H',N,f,'n=2f any works?',any(det_ok(r,N,f,.49) for r in itertools.combinations_with_replacement(R,2*f)),'all-ones 2f+1',det_ok([(1,)*N]*(2*f+1),N,f,.49))
# G: explicit linear codes
def span(cols_H,n): # codewords x with H x=0
    return [x for x in range(2**n) if not __import__('functools').reduce(lambda a,b:a^b,[cols_H[i] for i in range(n) if x>>i&1],0)]
for n in(12,13):
    C=span(list(range(1,n+1)),n); print('shortened Hamming',n,len(C),'dmin',min(pc(c) for c in C if c))
# Delsarte LP for A(n+1,even)
try:
    from scipy.optimize import linprog
    def K(n,k,x): return sum((-1)**j*comb(x,j)*comb(n-x,k-j) for j in range(k+1))
    def lp(n,d):
        ds=list(range(d,n+1,2))
        r=linprog([-1]*len(ds),A_ub=[[-K(n,k,i) for i in ds] for k in range(1,n//2+1)],b_ub=[comb(n,k) for k in range(1,n//2+1)])
        return 1-r.fun
    print('Delsarte LP',{(n,d):round(lp(n,d),3) for n,d in[(12,4),(13,4),(14,4),(22,10),(23,10),(24,10),(25,10),(26,10)]})
except Exception as e: print('no LP',e)
# I: greedy lexicode sizes d=10 small check via even-weight not attempted
print(round(time.time()-t0,1))

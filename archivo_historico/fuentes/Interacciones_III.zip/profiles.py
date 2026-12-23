"""Exact query counts and verification with mixed and missing interaction orders."""
from math import comb
from pathlib import Path
from flint import fmpz_mat
import csv,sys,time,random
out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
def choose(n,k):return comb(n,k) if 0<=k<=n else 0
def h(n,j):return choose(n,j)-choose(n,j-1)
def pack(n,k,J):
    active=sorted(set(J));M=set()
    for j in active:M.update((j-1,j))
    M=sorted(j for j in M if 0<=j<=min(k,n-k-1))
    return sum(h(n,j) for j in active),sum(h(n-1,j) for j in M),active,M
def counts(n,k,K,s=0):
    K=sorted(set(K));assert 1<=k<n and 1<=min(K)<=k and max(K)<=n and s>=0
    J=[]
    if n-k>s:
       for j in range(1,min(k,n-k)+1):
          orders=[l for l in K if j<=l<=n-j]
          if orders and orders[0]<=k and len(orders)>max(0,s-j+1):J.append(j)
    return pack(n,k,J)
def arbitrary(n,k,K,free):
    J=[]
    for j in range(1,min(k,n-k)+1):
       L=[l for l in K if j<=l<=n-j]
       if not L:continue
       r=lambda b:[choose(b-j,l-j) for l in L]
       a=[r(b) for b in free if j<=b<=n-j]
       if fmpz_mat(a+[r(k)]).rank()>(fmpz_mat(a).rank() if a else 0):J.append(j)
    return pack(n,k,J)
def run(maxn=7):
 start=time.time();total=0
 rng=random.Random(236)
 with open(out/'perfiles.csv','w',encoding='utf-8',newline='') as h0:
    w=csv.writer(h0);w.writerow(['n','k','ordenes','borrados','capas_gratis','rango_inicial','todos_directo','todos_formula','una_directo','una_formula','J','J_una'])
    encode=lambda q:','.join(map(str,sorted(q)))
    for n in range(2,maxn+1):
       layer=[[A for A in range(1<<n) if A.bit_count()==k] for k in range(n+1)]
       for code in range(1,1<<n):
          K=[j+1 for j in range(n) if (code>>j)&1]
          if min(K)>=n:continue
          supp=sum([layer[d] for d in K],[])
          # Build true score rows from every allowed nonempty support.
          f=[[int(X&T==T) for T in supp] for X in range(1<<n)]
          profile=[[int(T.bit_count()==t) for T in supp] for t in K]
          cases=[(s,list(range(n-s,n))) for s in range(n-min(K)+1)]
          cases+= [(-1,[j for j in range(1,n) if rng.random()<.42])]
          for s,B in cases:
             free=profile+[f[X] for b in B for X in layer[b]]
             b0=fmpz_mat(free).rank()
             for k in range(min(K),n):
                if s>n-k:continue
                a,b,J,M=arbitrary(n,k,K,B)
                if s>=0:assert (a,b,J,M)==counts(n,k,K,s),(n,k,K,s,J)
                aa=fmpz_mat(free+[f[x] for x in layer[k]]).rank()-b0
                bb=fmpz_mat(free+[f[x] for x in layer[k] if not x&1]).rank()-b0
                assert (a,b)==(aa,bb),(n,k,K,B,s,a,b,aa,bb)
                total+=1
                w.writerow([n,k,encode(K),s,encode(B),b0,aa,a,bb,b,encode(J),encode(M)])
       h0.flush();print(n,total,round(time.time()-start,1),flush=True)
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 7)

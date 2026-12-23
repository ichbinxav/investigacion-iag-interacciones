"""Direct integer rank verification. No floating point elimination is used."""
from pathlib import Path
from math import comb
from flint import fmpz_mat
import csv,sys,time
out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
def prediction(n,k,d,s):
 if s>=min(n-k,d):return 0,0
 return comb(n,min(d,k,n-k))-1,comb(n-1,min(d,k,n-1-k))
def value(X,T):return int(X&T==T)
def run(maximum):
 start=time.time()
 rows=[]
 for n in range(2,maximum+1):
    N=(1<<n)-1
    layer=[[A for A in range(N+1) if A.bit_count()==k] for k in range(n+1)]
    for d in range(1,n+1):
       supp=sum(layer[1:d+1],[])
       f=[[value(X,T) for T in supp] for X in range(N+1)]
       profile=[[int(T.bit_count()==h) for T in supp] for h in range(1,d+1)]
       free=profile.copy()
       for s in range(d+1):
          if s:free.extend([f[N^I] for I in layer[s]])
          r0=fmpz_mat(free).rank()
          for k in range(1,n):
             if s>min(n-k,d):continue
             # Raw side data followed by one query for each feasible competitor.
             whole=fmpz_mat(free+[f[x] for x in layer[k]]).rank()-r0
             one=fmpz_mat(free+[f[x] for x in layer[k] if not x&1]).rank()-r0
             a,b=prediction(n,k,d,s)
             assert (whole,one)==(a,b),(n,d,k,s,whole,one,a,b)
             rows.append([n,k,d,s,r0,whole,a,one,b])
    print(n,len(rows),round(time.time()-start,1),flush=True)
 with open(out/'rangos.csv','w',encoding='utf-8',newline='') as h:
    w=csv.writer(h);w.writerow(['n','k','d','s','rango_inicial','todas_matriz','todas_formula','una_matriz','una_formula']);w.writerows(rows)
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 8)

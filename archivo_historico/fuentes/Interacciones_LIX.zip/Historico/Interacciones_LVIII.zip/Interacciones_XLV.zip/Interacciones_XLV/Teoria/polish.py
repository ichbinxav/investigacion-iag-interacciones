import json,sympy as sp,sys
from fractions import Fraction as F
from game import cert,terminal
def polish(path):
 obj=json.load(open(path));n=obj['n'];B=obj['B'];d=obj['d']
 T=[(i,j,(1<<j)-(1<<i)) for i in range(n) for j in range(i+1,min(n,i+B)+1)]
 nT=len(obj['trees']);W=[F(w) for w,t in obj['trees']];R=F(obj['lower'])
 A=[[1]*nT];Y=[1]
 for x in range(1<<n):
    row=[]
    for p,t in obj['trees']:
        h=0
        while type(t)!=int:
            a,l,r=t;h|=1<<a;t=r if T[a][2]&x else l
        row.append(terminal(n,B,T,x,h,d))
    val=R*d*cert(x,n,B)
    if abs(sum(v*w for v,w in zip(row,W))-val)<1e-8:
        A.append(row);Y.append(val)
 M=sp.Matrix(A);p=sp.linsolve((M,sp.Matrix(Y)));s=list(p)[0]
 print(path,nT,M.rank())
 assert all(x.is_Rational and x>=0 for x in s)
 obj['trees']=[[str(x),t] for x,(_,t) in zip(s,obj['trees']) if x]
 obj['upper']=str(R)
 json.dump(obj,open(path,'w'))
for p in sys.argv[1:]:polish(p)

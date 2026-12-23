"""Exact certificate. Python 3 standard library only."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt
def dot(x,y):return sum(a*b for a,b in zip(x,y))
F=[]
for j in range(3):
    for k in range(16):
        row=[]
        for i in range(16):
            a,b,c,d=[(i>>s)&1 for s in range(4)]
            row.append((-1)**((i&k).bit_count()+[0,a*c+b*d,a*d+b*c+b*d][j]))
        F.append(row)
assert all(r[0]==1 for r in F)
for i,j in product(range(48),repeat=2):
    assert abs(dot(F[i],F[j]))==(4 if i//16!=j//16 else 16*int(i==j))
# For any partition, the unsigned adjacency eigenvalue is bounded by the
# largest root of t^3-21t-36. The case (3,3,2) attains it.
for x in range(9):
    for y in range(9-x):
        z=8-x-y
        assert x*y+y*z+z*x<=21 and x*y*z<=18
ids=[0,1,2,28,29,30,36,37]
sgn=[1,-1,-1,1,-1,-1,1,-1]
for p,q in product(range(8),repeat=2):
    i,j=ids[p],ids[q]
    assert dot(F[i],F[j])*sgn[p]*sgn[q]==(4 if i//16!=j//16 else 16*int(i==j))
# lambda=26-2sqrt(57) > 10.9003
L=Q(109003,10000)
assert 26>L and (26-L)**2>228
a=Q(103,1000)
assert a*L>1
v=(1+8*a/(a*L-1))/(48*a-1)
R2=640*a+4*(1+v)
assert R2<Q(8818,1000)**2
print('exact test passed; witness',ids,'bound squared <=',R2)
print('illustrative only:',26-2*sqrt(57),sqrt(R2))
# Lower witness for the true radius at eps=1.
for q in range(16):
    w=[]
    for i in range(16):
        a,b,c,d=[(i>>s)&1 for s in range(4)]
        w.append((-1)**((i&q).bit_count()+a*c+a*d+b*c))
    if sum(w)==-4:break
assert sum(w)==-4
u=w.copy();u[0]+=2
assert sum(u)==-2 and dot(u,u)==24
assert all(abs(dot(f,u)+sum(u))<=4 for f in F)
print('lower witness',u,'square',dot(u,u))

from fractions import Fraction as F
from sense import bound
v=[(F(75,2)-2*t)/(16-t-r)+F(75,2*r) for t in range(15) for r in range(1,16-t)]
assert min(v)==F(75,8)
print(len(v),min(v))
for i in [99,100,111]:print(i,bound(i))
assert bound(100)[2] and not bound(99)[2]

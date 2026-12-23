from residual import ResidualOracle,real_read
from engine import recover
import math
ncase=0
for n in range(1,9):
 order=list(range(n))
 for z in range(1<<n):
  for y in range(1<<n):
   O=ResidualOracle(real_read(y),z);assert recover(O,order,'moment6')^z==y
   ncase+=1
print('Exhaustive residual reconstruction:',ncase)
for t in [1,2,3,4,8,16]:
 print(t,math.ceil(math.log2(math.comb(128,t))/math.log2(130*t+1)),t)

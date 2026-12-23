from controller32 import ResidualController
from experiment import blocks
from residual import real_read
from pathlib import Path
import numpy as np
n=0
for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
 c=ResidualController()
 for j,(b,x,y) in enumerate(blocks(f)):
  if j>=10:break
  z,m=c.acquire(x,real_read(y),real_read(y));assert z==y;n+=1
# A lying acquisition channel with a correct independent verification must reject false models.
c=ResidualController()
try:c.acquire(np.zeros(128),real_read(0),real_read(1))
except ValueError:pass
else:raise AssertionError('failed to reject')
assert c.pred.N==0
print(n,'API blocks; rejection does not update model')

import numpy as np,time,torch;torch.set_num_threads(3)
a=np.random.rand(4096,4864).astype('f')
for _ in range(2):
 t=time.time();a.T@a;print('numpy gram',time.time()-t);b=torch.from_numpy(a);t=time.time();b.T@b;print('torch gram',time.time()-t)
from scipy.linalg import blas
t=time.time();blas.ssyrk(1.,a.T,lower=0);print('scipy ssyrk',time.time()-t)
print(torch.__config__.show()[:600])

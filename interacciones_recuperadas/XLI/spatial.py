import numpy as np
from sklearn.datasets import load_digits
from xli import replay
from time import perf_counter
def paths(a):
    s=a.copy();s[1::2]=s[1::2,::-1]
    return [a.ravel().tolist(),a.T.ravel().tolist(),s.ravel().tolist()]
a=load_digits().images>8
tot=np.zeros(4,dtype=int);cost=np.zeros(3);start=perf_counter()
for im in a:
    k=cost.argmin();p=paths(im.astype(int))
    c=np.array([replay(x,(16,1),None,()) for x in p])
    tot[:3]+=c;tot[3]+=c[k];cost=.95*cost+c
print(len(a),tot,'elapsed_s_all_replays',perf_counter()-start)

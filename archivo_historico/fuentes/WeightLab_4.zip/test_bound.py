"""Finite check of the local identity, independent of the language experiment."""
import numpy as np
rng=np.random.default_rng(20261220);maximum=0.
for _ in range(100):
 h=rng.normal(size=64);r=rng.normal(size=(64,32));l=1.e-6
 c=h@h+l;p=r.T@h/c
 for a in (0.,.25,.65,1.,1.5,2.):
    y=a*p
    delta=np.sum(r*r)-np.sum((r-np.outer(h,y))**2)-l*(y@y)
    predicted=a*(2-a)*c*(p@p)
    maximum=max(maximum,abs(delta-predicted))
    assert delta>=-1.e-9 and maximum<1.e-9
print(600,maximum)

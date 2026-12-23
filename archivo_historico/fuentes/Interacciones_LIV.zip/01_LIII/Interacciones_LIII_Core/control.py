import numpy as np
def alarm(n,read,capacity,threshold=.9,eps=0):
    if n<1 or capacity<1 or eps<0:raise ValueError()
    uncertain=False
    for j,i in enumerate(range(0,n,capacity),1):
        m=read(i,min(i+capacity,n))
        if not np.isfinite(m):return None,j
        if m-eps>=threshold:return True,j
        uncertain|=m+eps>=threshold
    return (None if uncertain else False),j
def upper(sigma_min,noise,residual):
    if sigma_min<=0:return np.inf
    return np.hypot(noise/sigma_min,residual)

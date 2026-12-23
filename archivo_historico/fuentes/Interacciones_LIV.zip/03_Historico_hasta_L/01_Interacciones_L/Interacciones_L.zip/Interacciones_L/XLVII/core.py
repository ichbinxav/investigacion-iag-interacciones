import numpy as np
def robust_weights(direction):
    # Each row of each group is a vector inside one independently observed cell.
    return np.concatenate([g.argsort(axis=-1,kind='stable').argsort(axis=-1) for g in direction],axis=-1).astype(float)
def choose(candidates,variance,noise,cost,minimum,price=0.):
    # variance callback gives (squared norm of Cw, w'Cw) for normalized w.
    best=(0.,None)
    for k,(w,separation) in enumerate(candidates):
        if separation<minimum:continue
        num,var=variance(w)
        if var+noise[k]**2<=0:continue
        value=num/(var+noise[k]**2)-price*cost[k]
        if value>best[0]:best=(value,k)
    return best

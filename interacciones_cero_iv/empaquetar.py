import numpy as np
def pack(q):
    z=q.clip(-32,31)
    row,col=np.nonzero(q!=z)
    delta=(q[row,col].astype('i4')-z[row,col])
    off=np.r_[0,np.bincount(row,minlength=len(q)).cumsum()].astype('i4')
    a=(z+32).astype('u1').reshape(len(q),2,4,64)
    b=a[:,:,:3,:].copy()
    for i in range(3):b[:,:,i,:]|=((a[:,:,3,:]>>(2*i))&3)<<6
    check=np.empty_like(a)
    check[:,:,:3,:]=b&63
    check[:,:,3,:]=sum((b[:,:,i,:]>>6)<<(2*i) for i in range(3))
    decoded=check.reshape(q.shape).astype('i4')-32
    decoded[row,col]+=delta
    assert np.array_equal(decoded,q)
    return b,off,col.astype('i4'),delta

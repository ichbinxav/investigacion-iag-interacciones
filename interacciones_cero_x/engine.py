from init import *
import ctypes as ct
lib=ct.CDLL(str(base/'batch.so'))
for f,num in [(lib.direct,3),(lib.run,8)]:
    f.argtypes=[ct.c_int]+[ct.c_void_p]*num;f.restype=None
N=len(W)
assert W.flags.c_contiguous and W.dtype==np.float32 and W.shape==(50304,512)
assert np.max(abs(W))<=1 and np.max(abs(u))<=1 and np.max(abs(mta[:,3]))<=4 and np.max(abs(mta[:,0]))<=.01
assert np.max(abs(q.astype(int)))<=64
norms=np.linalg.norm(W.astype('d'),axis=1)
idx=(64+np.argsort(-norms[64:])).astype('i4')
bounds=norms[idx[::16]].copy()
Q=q[idx].copy();M=np.column_stack([mta,sums.astype('d')*32896])[idx].copy()
assert np.array_equal(q.astype('d')*mta[:,0,None],(q*mta[:,0,None].astype('f')).astype('d'))
ptr=[a.ctypes.data for a in (u,Q,M,idx,bounds)]
setup=time.perf_counter()-start
def integer(x):
    p,d=float(x).as_integer_ratio()
    return p<<(150-d.bit_length())
def exact_top(w,x):
    import heapq
    a=list(map(integer,x))
    return heapq.nlargest(3,range(len(w)),key=lambda i:(sum(integer(v)*t for v,t in zip(w[i],a)),-i))
def query(x,fast=True):
    assert x.dtype==np.float32 and x.shape==(512,) and x.flags.c_contiguous and np.max(abs(x))<=1024
    out=np.zeros(7,'i4')
    if fast:lib.run(N,W.ctypes.data,x.ctypes.data,*ptr,out.ctypes.data)
    else:lib.direct(N,W.ctypes.data,x.ctypes.data,out.ctypes.data)
    if out[3]:out[:3]=exact_top(W,x) if np.any(x) else [0,1,2]
    return out
assert list(query(np.zeros(512,'f'))[:3])==[0,1,2]
assert exact_top(np.eye(4,dtype='f'),np.array([0,1,1,1],'f'))==[1,2,3]
lib.batch.argtypes=lib.run.argtypes;lib.batch.restype=None
t=time.perf_counter()
R=M.copy()
R[:,3]+=R[:,0]*(Q.astype('d')@u.astype('d'))
R[:,4]/=257
args=[a.ctypes.data for a in (u,Q,R,idx,bounds)]
extra=time.perf_counter()-t
def many(X):
    assert X.shape==(8,512) and X.dtype==np.float32 and X.flags.c_contiguous and np.max(abs(X))<=1024
    out=np.empty(34,'i4')
    lib.batch(N,W.ctypes.data,X.ctypes.data,*args,out.ctypes.data)
    rows=out[:32].reshape(8,4)
    for i in np.flatnonzero(rows[:,3]):
        rows[i,:3]=exact_top(W,X[i]) if X[i].any() else [0,1,2]
    return rows[:,:3],out[32:],rows[:,3].sum()

def dispatch(X):
    """Caso WL7 de ocho estados válidos o ruta entera conservadora."""
    from exact import rank
    if X.ndim!=2 or X.dtype!=np.float32 or X.shape[1]!=512 or not len(X):raise ValueError
    if len(X)==8 and X.flags.c_contiguous and np.max(np.abs(X))<=1024:
        return many(X)[0]
    return np.array([rank(W,row) for row in X])

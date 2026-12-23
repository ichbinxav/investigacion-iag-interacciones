from init import *
import ctypes as ct
lib=ct.CDLL(str(base/'core.so'))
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
lib.single.argtypes=lib.direct.argtypes;lib.single.restype=None
r={'setup':setup}
import hashlib
for f in ['fresh','audit']:
    results={}
    for mode in (['direct','ix'] if f=='fresh' else ['ix','direct']):
        ids=[];t=time.perf_counter()
        for seq in np.load(iv/(f+'.npy')):
            for j in range(16):x=red.step(seq[j],j)
            for j in range(32):
                y=query(x,mode=='ix')[:3];ids.append(y.copy())
                if j<31:x=red.step(int(y[0]),16+j)
        results[mode]=time.perf_counter()-t
        if mode==('direct' if f=='fresh' else 'ix'):ref=np.stack(ids)
        else:assert np.array_equal(ref,np.stack(ids))
    results['hash']=hashlib.sha256(ref.tobytes()).hexdigest()
    results['single']=0;results['differences']=0
    out=np.zeros(4,'i4')
    for s,seq in enumerate(np.load(iv/(f+'.npy'))):
        for j in range(16):x=red.step(seq[j],j)
        for j in range(32):
            t=time.perf_counter();lib.single(N,W.ctypes.data,x.ctypes.data,out.ctypes.data)
            results['single']+=time.perf_counter()-t
            results['differences']+=int(not np.array_equal(out[:3],ref[s*32+j]))
            if j<31:x=red.step(int(ref[s*32+j,0]),16+j)
    print(results,flush=True);r[f]=results
    (base/'controls.json').write_text(json.dumps(r,indent=2))

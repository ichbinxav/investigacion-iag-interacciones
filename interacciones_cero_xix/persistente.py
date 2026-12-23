"""WeightLab P(E8) exact reconstruction and certified filtering, no dense W."""
import numpy as np,ctypes as ct,struct,time
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libpersistente.so')))
p=ct.c_void_p
lib.build.argtypes=[ct.c_int]+[p]*5;lib.build.restype=p
lib.release.argtypes=[p]
lib.ask.argtypes=[p,p,p,ct.c_int];lib.ask.restype=ct.c_int
lib.ask_exact.argtypes=[p,p,p];lib.ask_exact.restype=ct.c_int
lib.reconstruct.argtypes=[p,ct.c_int,p];lib.reconstruct.restype=None
lib.exceptions_count.argtypes=[p];lib.exceptions_count.restype=ct.c_uint64
class Index:
    def __init__(self,model,mode=6):
        from pack import unframe
        import entropy,lattice
        arr=model.idx['embed_out.weight'];n=sum(sh[0] for _,sh,_,_ in arr)
        if n%16 or n<16:raise ValueError('shape')
        q=np.empty((n,512),'i1');rows=np.empty(n,'f');ks=np.empty(n,'f');proj=np.empty(n,'f')
        u=None;seen=np.zeros(n,'?');read=0
        for i,sh,o,bn in arr:
            if sh[1]!=512 or i<0 or i+sh[0]>n or seen[i:i+sh[0]].any():raise ValueError('shape')
            model.file.seek(o);b=model.file.read(bn);read+=len(b)
            if b[:1]!=b'P':raise ValueError('not P')
            ub,b=unframe(b[1:]);ab,b=unframe(b)
            axis=np.frombuffer(ub,'<f4').copy()
            if axis.shape!=(512,) or not np.isfinite(axis).all() or abs(axis).max()>1:raise ValueError('axis')
            if u is None:u=axis
            elif not np.array_equal(u,axis):raise ValueError('different axes')
            a=np.frombuffer(ab,'<f4').reshape(sh[0],1)
            if b[:1]!=b'E':raise ValueError('not E8')
            b=b[1:];cent=struct.unpack_from('<I',b)[0]
            if cent!=0:raise ValueError('center')
            end=512+sh[0];coeff=np.frombuffer(b,'<f2',end,4).astype('f')
            if not np.all(coeff[:512]==1):raise ValueError('scale')
            row=coeff[-sh[0]:]
            if not np.isfinite(row).all() or np.any(row<0) or np.any(row>1):raise ValueError('row')
            sym=entropy.decode(b[4+2*end:],max_elements=sh[0]*512).reshape(sh)
            lam=lattice.decode(sym);qq=lam*2
            if (qq.min()<-64 or qq.max()>63 or not np.all(qq==np.rint(qq))):raise ValueError('integer range')
            w0=lam*row[:,None]
            # same FP32 matrix product and shape as pack.unpack's P correction
            k=(a-w0@u.reshape(512,1)).reshape(-1)
            if not np.isfinite(k).all() or abs(k).max()>32:raise ValueError('correction')
            sl=slice(i,i+sh[0]);q[sl]=qq.astype('i1');rows[sl]=row;ks[sl]=k;proj[sl]=a[:,0];seen[sl]=True
        if not seen.all():raise ValueError('missing rows')
        self.n=n;self.read=read;self.mode=mode
        # Header projection only affects order, not correctness.
        ids=np.argsort(-proj).astype('i4')
        self.ptr=lib.build(n,*[a.ctypes.data for a in (q,rows,ks,u,ids)])
        if not self.ptr:raise ValueError('IEEE')
        self.exceptions=int(lib.exceptions_count(self.ptr))
    def __del__(self):
        if getattr(self,'ptr',None):lib.release(self.ptr)
    def ask(self,x,mode=None):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all():raise ValueError('x')
        x=np.ascontiguousarray(x);out=np.zeros(14,'i4')
        rc=lib.ask(self.ptr,x.ctypes.data,out.ctypes.data,self.mode if mode is None else mode)
        if rc==-2:
            out.fill(0);rc=lib.ask_exact(self.ptr,x.ctypes.data,out.ctypes.data)
        if rc:raise ValueError('domain or IEEE environment')
        return out
    def reconstruct(self,i):
        if not 0<=i<self.n:raise ValueError('row')
        a=np.empty(512,'f');lib.reconstruct(self.ptr,i,a.ctypes.data);return a

# Use only for immutable verified sidecars; an untrusted file must be hashed/validated before mapping.
lib.save.argtypes=[p,ct.c_char_p];lib.save.restype=ct.c_int
lib.load.argtypes=[ct.c_char_p];lib.load.restype=p
lib.rows_count.argtypes=[p];lib.rows_count.restype=ct.c_int
lib.metadata_bytes.argtypes=[p];lib.metadata_bytes.restype=ct.c_uint64
def save(index,path):
    if lib.save(index.ptr,str(path).encode()):raise OSError('save')
def load(path,mode=1):
    a=Index.__new__(Index);a.ptr=lib.load(str(path).encode())
    if not a.ptr:raise ValueError('invalid sidecar')
    a.n=lib.rows_count(a.ptr);a.mode=mode;a.exceptions=int(lib.exceptions_count(a.ptr));a.metadata=int(lib.metadata_bytes(a.ptr))
    return a

def sha256(path):
    import hashlib
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def save_bound(index,path,checkpoint):
    """Packaging-time operation; hashes the original file and complete sidecar."""
    import json,os
    path=Path(path);tmp=path.with_suffix(path.suffix+'.tmp')
    save(index,tmp);os.replace(tmp,path)
    manifest=dict(format='IC19P201',checkpoint_sha256=sha256(checkpoint),sidecar_sha256=sha256(path),size=path.stat().st_size)
    mp=path.with_suffix(path.suffix+'.json');mt=mp.with_suffix(mp.suffix+'.tmp')
    mt.write_text(json.dumps(manifest,indent=2));os.replace(mt,mp)
    return manifest

def load_bound(path,expected_checkpoint_sha256,mode=1,*,verify=True):
    """verify=False only if the immutable sidecar has already been verified."""
    import json
    path=Path(path);m=json.loads(path.with_suffix(path.suffix+'.json').read_text())
    if m['format']!='IC19P201' or m['checkpoint_sha256']!=expected_checkpoint_sha256 or m['size']!=path.stat().st_size:raise ValueError('manifest mismatch')
    if verify and sha256(path)!=m['sidecar_sha256']:raise ValueError('sidecar hash mismatch')
    return load(path,mode)

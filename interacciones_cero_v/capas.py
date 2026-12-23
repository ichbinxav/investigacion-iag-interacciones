import ctypes as ct,numpy as np
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libcapas.so')))
lib.filas.argtypes=[ct.c_int,ct.c_int]+[ct.c_void_p]*4
lib.filas.restype=None
class E8:
    def __init__(self,m,k,original):
        import entropy,lattice
        [(i,(n,d),o,b)]=m.idx[k]
        m.file.seek(o);v=m.file.read(b)
        assert v[:5]==b'E'+bytes(4) and d%16==0
        coeff=np.frombuffer(v,'<f2',n+d,5).astype('f')
        self.col=coeff[:d];self.row=coeff[d:]/2
        q=lattice.decode(entropy.decode(memoryview(v)[5+2*(n+d):],max_elements=n*d).reshape(n,d))*2
        assert np.isfinite(q).all() and (q==np.rint(q)).all()
        self.c=q.clip(-128,127).astype('i1')
        self.pos=np.flatnonzero(q!=self.c).astype('i4')
        self.val=original.ravel()[self.pos].copy()
        self.nbytes=sum(x.nbytes for x in vars(self).values())
        self.n=n;self.d=d
        self.shape=(n,d)
        # The workspace holds only one tile. Concurrent users need separate buffers.
        self.tile=min(256,262144//d)
        assert n%self.tile==0
        self.tiles=[]
        for start in range(0,n,self.tile):
            lo,hi=np.searchsorted(self.pos,[start*d,(start+self.tile)*d])
            self.tiles.append((start,self.c.ctypes.data+start*d,self.row.ctypes.data+4*start,int(lo),int(hi)))
        buf=np.empty((self.tile,d),'f')
        for entry in self.tiles:
            self.read(buf,entry)
            assert buf.tobytes()==original[entry[0]:entry[0]+self.tile].tobytes()
    def read(self,t,e):
        start,c,r,lo,hi=e
        lib.filas(self.tile,self.d,c,r,self.col.ctypes.data,t.ctypes.data)
        if hi>lo:t.ravel()[self.pos[lo:hi]-start*self.d]=self.val[lo:hi]
    @property
    def T(self):
        a=np.empty((self.n,self.d),"f")
        for e in self.tiles:self.read(a[e[0]:e[0]+self.tile],e)
        return a.T
    def __matmul__(self,x):
        t=np.empty((self.tile,self.d),'f')
        y=np.empty(self.n,'f')
        for entry in self.tiles:
            self.read(t,entry)
            np.dot(t,x,out=y[entry[0]:entry[0]+self.tile])
        return y
def reducir(red):
    info=[]
    for k,W in red.weights.items():
        if W.ndim==2:
            obj=E8(red.m,k,W)
            red.weights[k]=obj
            info.append((k,W.nbytes,obj.nbytes,len(obj.pos)))
    return info

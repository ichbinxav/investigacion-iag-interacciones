"""Contraste independiente de top 3 exacto por enteros de Python."""
import ctypes as ct
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np

base=Path(__file__).resolve().parent
seed=29127
rng=np.random.default_rng(seed)
D=512
f=np.float32
u=np.uint32
M=np.finfo(f).max
s=np.float32(2.**-149)

def scaled(v):
    a,d=float(v).as_integer_ratio()
    return a*(2**149//d)

def random_finite(shape):
    raw=rng.integers(0,2**32,size=shape,dtype='u4')
    bad=(raw&0x7f800000)==0x7f800000
    raw[bad]&=u(0xff7fffff)
    return raw.view('f')

def cases():
    x=np.zeros(D,'f')
    w=np.zeros((7,D),'f')
    yield 'vacio',w[:0],x
    yield 'una',w[:1],x
    yield 'dos',w[:2],x
    yield 'nulos',w,x
    x[:]=M;w[:]=M
    w[0]*=-1;w[1]*=-1
    yield 'maximos',w,x
    yield 'minimos',-w,x
    # ±M² domina hasta que se cancela. Los puestos se deciden por ±2^-298.
    x[:]=0;x[:3]=M,s,M
    w[:]=0;w[:,0]=M;w[:,2]=-M
    w[:,1]=[0,-s,s,s,-s,2*s,3*s]
    yield 'cancelacion',w,x
    yield 'cancelacion_signo',-w,x
    tiny=np.array([0.,-0.,s,-s,2*s,-2*s,M,-M,1.,-1.,np.finfo(f).tiny,-np.finfo(f).tiny],dtype='f')
    for _ in range(100):
        w=rng.choice(tiny,size=(11,D));x=rng.choice(tiny,size=D)
        yield 'extremos',w,x
    for _ in range(200):
        x=random_finite(D);w=random_finite((8,D))
        w[3]=w[1];w[7]=w[5]
        yield 'bits',w,x
    for _ in range(250):
        x=random_finite(D);x[1::2]=x[::2];x[-1]=s;x[-2]=1.
        w=random_finite((10,D));w[:,1::2]=-w[:,::2]
        w[:,-2]=rng.choice(tiny);w[:,-1]=rng.choice(tiny,size=len(w))
        yield 'cancelacion_extrema',w,x
    for _ in range(150):
        x=rng.normal(size=D).astype('f')
        w=rng.normal(size=(15,D)).astype('f')
        yield 'normales',w,x

def verify(fn):
    fn.argtypes=[ct.c_int]+[ct.c_void_p]*4
    fn.restype=ct.c_int
    stats={}
    for name,w,x in cases():
        assert w.flags.c_contiguous and w.dtype==f and x.flags.c_contiguous and x.dtype==f
        out=np.zeros(3,'i4')
        lo=np.zeros(1,'d')
        k=fn(len(w),w.ctypes.data,x.ctypes.data,out.ctypes.data,lo.ctypes.data)
        if k<0:raise RuntimeError('Desactivar FTZ y DAZ, redondeo al más próximo')
        vi=list(map(scaled,x))
        scores=[sum(scaled(a)*b for a,b in zip(row,vi)) for row in w]
        ids=sorted(range(len(w)),key=lambda i:(-scores[i],i))
        expected=(ids+[-1]*3)[:3]
        assert out.tolist()==expected,(name,out,expected)
        if len(w)<3:assert lo[0]==-np.inf
        else:
            a,d=float(lo[0]).as_integer_ratio()
            assert a*2**298<=d*scores[ids[2]]
        row=stats.setdefault(name,dict(casos=0,filas=0,comparaciones_enteras=0))
        row['casos']+=1;row['filas']+=len(w);row['comparaciones_enteras']+=k
    res=dict(semilla=seed,dim=D,totales={key:sum(row[key] for row in stats.values()) for key in next(iter(stats.values()))},detalle=stats)
    print(res['totales'])
    return res

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as loc:
        so=str(Path(loc)/'xi_exacto.so')
        flags=['-fsanitize=undefined','-fno-sanitize-recover=all'] if '--ubsan' in sys.argv else []
        subprocess.run(['g++','-O3','-march=native','-ffp-contract=off','-std=c++17','-shared','-fPIC',*flags,str(base/'bridge.cpp'),'-o',so],check=True)
        res=verify(ct.CDLL(so).rank512)
        (base/'resultado.json').write_text(json.dumps(res,indent=2)+'\n')

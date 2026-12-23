import ctypes as C, pathlib, itertools, numpy as np
from scipy.special import ndtri
from scipy.linalg import hadamard
R_=pathlib.Path(__file__).resolve().parent; L=C.CDLL(str(R_/'libvq.so')); P=C.c_void_p; I=C.c_int; N=C.c_long; F=C.c_float
L.rejilla.argtypes=[P,P,N,I,I,I,P,P,P,I,I,I]; L.rejilla.restype=None
L.rejilla_fija.argtypes=[P,P,N,I,I,I,I,P,I,F,P]; L.rejilla_fija.restype=C.c_double
L.e8_plano.argtypes=[P,P,N,I,P,P,F,F]; L.e8_grupo.argtypes=[P,P,N,I,P,P,F,F,P,I]
L.aq_diag.argtypes=[P,I,I,P,I,P,P,I,I,P]; L.aq_H.argtypes=[P,P,P,I,I,P,I,P,P,I,I,I,P]
SIGN=np.random.default_rng(19).choice([-1,1],128).astype('f')
f4=lambda x:np.ascontiguousarray(x,dtype='f4')
def lut0(b): return (ndtri((np.arange(2<<b)+.5)/(2<<b))*1.35).astype('f')
UNG={2:(0o2,0o7),3:(0o4,0o13),4:(0o4,0o23),5:(0o10,0o45),6:(0o24,0o103),7:(0o126,0o235),8:(0o362,0o515)}  # (h1,h0); v=2 con h0=7 reproduce el codec
par=lambda x:np.array([bin(i).count('1')&1 for i in x.ravel()]).reshape(x.shape)
def tabla_tcq(b,v,lut=None):
    lut=lut0(b) if lut is None else lut; p,c=np.meshgrid(np.arange(1<<v),np.arange(1<<b),indexing='ij'); w=p*2+(c&1); h1,h0=UNG[v]
    return f4(lut[(c>>1)*4+par(w&h1)+2*par(w&h0)].ravel())
def rejilla(x,b,v,r,T,cola=0,refina=None,rota=1,bytes_=False):
    refina=(2 if cola else 3) if refina is None else refina; x=f4(x); y=np.empty_like(x); assert x.shape[-1]%128==0; T=f4(T); assert T.size==1<<(v+b)
    o=np.empty((x.size//128,16*b+2),'u1') if bytes_ else None
    L.rejilla(x.ctypes.data,y.ctypes.data,x.size,b,v,r,T.ctypes.data,SIGN.ctypes.data,o.ctypes.data if bytes_ else None,refina,cola,rota)
    return (y,o) if bytes_ else y
def decodifica(o,b,v,r,T,cola=0):
    s=o[:,:2].copy().view('<f2').astype('f'); c=np.unpackbits(o[:,2:],axis=1,bitorder='little').reshape(-1,128,b)@(2**np.arange(b))
    p=np.zeros(len(c),int); u=c&((1<<r)-1); m=(1<<v)-1
    if cola:
        for i in range(128-(v+r-1)//r,128): p=((p<<r)|u[:,i])&m
    z=np.empty(c.shape,'f')
    for i in range(128): z[:,i]=T[(p<<b)|c[:,i]]; p=((p<<r)|u[:,i])&m
    return ((z*s)@hadamard(128).astype('f'))*SIGN/128
def fija(x,b,v,r,T,cola=0,sc=1.,largo=128,vent=False,rec=False):
    x=f4(x);T=f4(T);w=np.empty(x.size,'i4') if vent else None;y=np.empty_like(x) if rec else None
    e=L.rejilla_fija(x.ctypes.data,y.ctypes.data if rec else None,x.size,largo,b,v,r,T.ctypes.data,cola,sc,w.ctypes.data if vent else None);return e,w,y
def aprende(b,v,r,T,x,it=25,cola=1):
    h=[];T=f4(T).copy()
    for k in range(it):
        e,w,_=fija(x,b,v,r,T,cola,vent=True); h.append(e); n=np.bincount(w,minlength=T.size); s=np.bincount(w,x.ravel(),minlength=T.size); T=f4(np.where(n>0,s/np.maximum(n,1),T))
        if k>5 and h[-2]-e<1e-5*e: break
    return T,h
# --- E8P (QuIP#): 227 absolutos semienteros de norma^2<=10 + 29 de norma^2=12 (la eleccion de esos 29 es MIA, no la del articulo)
def e8p():
    S=[s for s in itertools.product((.5,1.5,2.5),repeat=8) if sum(a*a for a in s)<=10]; assert len(S)==227
    X=[s for s in itertools.product((.5,1.5,2.5),repeat=8) if sum(a*a for a in s)==12]; X=[X[i] for i in np.random.default_rng(3).permutation(len(X))[:29]]
    S=np.array(S+X,'f'); pr=(S.sum(1).astype(int)&1).astype('f') # paridad de signos negativos necesaria para suma par
    return f4(np.c_[S,pr])
def e8_1bit():
    A=[v for v in itertools.product((-1,0,1),repeat=8) if sum(map(abs,v))==2]+[tuple(a/2 for a in v) for v in itertools.product((-1,1),repeat=8) if (sum(v)//2)%2==0]+[(0,)*8]; assert len(A)==241
    B=[tuple((2 if s else -2) if i==j else 0 for i in range(8)) for j in range(8) for s in (0,1)][:15]
    return f4(np.array(A+B))
S8=e8p(); C1=e8_1bit()
def e8_plano(x,et,rel,sc):
    x=f4(x);y=np.empty_like(x);L.e8_plano(x.ctypes.data,y.ctypes.data,x.size,et,S8.ctypes.data,C1.ctypes.data,rel,sc);return y
def e8_grupo(x,et,rel,un,refina=3):
    x=f4(x);y=np.empty_like(x);L.e8_grupo(x.ctypes.data,y.ctypes.data,x.size,et,S8.ctypes.data,C1.ctypes.data,rel,un,SIGN.ctypes.data,refina);return y

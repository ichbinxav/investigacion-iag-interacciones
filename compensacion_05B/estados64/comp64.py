"""Compensacion LDL (comp.py) con la rejilla de 2^v estados y tabla aprendida. Mismos bytes por grupo: FP16 + 128 codigos de b bits. Sin escala por columna."""
import sys,pathlib,ctypes as C,numpy as np
A=pathlib.Path(__file__).resolve().parent; S='/private/tmp/claude-501/s/042050857586/scratchpad/'; sys.path[:0]=[S+'compensacion/lib']
import comp,scipy.linalg as sl
L=C.CDLL(str(A/'libmotor64.so'));P=C.c_void_p;I=C.c_int;L.rejillaS.argtypes=[P,P,I,I,I,P,P,P,P,I];L.rejillaS.restype=None;L.decodificaS.argtypes=[P,P,C.c_long,I,I,P,P];L.decodificaS.restype=None
TB={k:np.ascontiguousarray(v,'f') for k,v in np.load(A/'tablas64.npz').items()}
def cuantiza(W,b,H=None,v=6,T=None,amort=.01,refine=3):
 W=np.ascontiguousarray(W,'f');m,n=W.shape;G=n//128;assert n%128==0;T=np.ascontiguousarray(TB[f'b{b}_v{v}'] if T is None else T,'f');assert T.size==1<<(v+b);Z=comp.rotar(W)
 if H is not None:Hs=comp.rotarH(np.array(H,'f8'));caja=[Hs];del Hs;U,D=comp.ldl(caja,amort,propia=True)
 O=np.empty((m,G,16*b+2),'u1');E=np.zeros((m,n),'f');R=np.empty((m,128),'f')
 for g in range(G):
  a,z=g*128,g*128+128;X=Z[:,a:z];Ug,Dg=np.eye(128,dtype='f'),np.ones(128,'f')
  if H is not None:
   Ub=U[a:z,a:z]
   if g:B=sl.solve_triangular(Ub.T,U[:a,a:z].T,lower=True,unit_diagonal=True,check_finite=False).T;X=X+E[:,:a]@np.ascontiguousarray(B,'f')
   Ug=np.ascontiguousarray(Ub,'f');Dg=np.ascontiguousarray(D[a:z]/D[a:z].mean(),'f')
  X=np.ascontiguousarray(X,'f');r=np.empty((m,128),'f');o=np.empty((m,16*b+2),'u1')
  def f(k):i,j=k;L.rejillaS(X[i:j].ctypes.data,r[i:j].ctypes.data,j-i,b,v,Ug.ctypes.data,Dg.ctypes.data,T.ctypes.data,o[i:j].ctypes.data,refine)
  list(comp.POOL.map(f,comp._trozos(m)));O[:,g]=o;E[:,a:z]=Z[:,a:z]-r
 return decodifica(O,b,v,T),O,None
def decodifica(O,b,v=6,T=None):
 T=TB[f'b{b}_v{v}'] if T is None else T;m,G,k=O.shape;O=np.ascontiguousarray(O);Y=np.empty((m,G*128),'f')
 list(comp.POOL.map(lambda t:L.decodificaS(O[t[0]:t[1]].ctypes.data,Y[t[0]:t[1]].ctypes.data,(t[1]-t[0])*G,b,v,T.ctypes.data,comp.SIGN.ctypes.data),comp._trozos(m)));return Y

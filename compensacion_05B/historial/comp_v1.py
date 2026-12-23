"""Compensacion de error (LDL por bloques de 128) para el codec de rejilla + Hadamard y para una cuadricula escalar."""
import ctypes as C, pathlib, sys, importlib.util, numpy as np, scipy.linalg as sl
from concurrent.futures import ThreadPoolExecutor
AQUI=pathlib.Path(__file__).resolve().parent
_sp=importlib.util.spec_from_file_location('codec_ref',str(AQUI.parent.parent/'cabeza/lib/codec.py'));ref=importlib.util.module_from_spec(_sp);_sp.loader.exec_module(ref)
M=C.CDLL(str(AQUI/'libmotor.so'));P=C.c_void_p;I=C.c_int;L=C.c_long
M.rotar.argtypes=[P,P,L,P];M.desrotar.argtypes=[P,P,L,P];M.rejilla.argtypes=[P,P,I,I,P,P,P,P,I];M.escalar.argtypes=[P,P,I,I,P,P,P,I]
SIGN=np.ascontiguousarray(ref.SIGN,'f');HILOS=3;POOL=ThreadPoolExecutor(HILOS)
ROT=(ref.H*SIGN[None,:]).T.astype('f8')/np.sqrt(128)          # x (fila) -> z = x @ ROT ; ortonormal
def _trozos(m):
 c=np.linspace(0,m,HILOS*4+1).astype(int);return [(a,b) for a,b in zip(c[:-1],c[1:]) if b>a]
def escala_col(diagH):
 "La escala por columna del proyecto: raiz de la energia, / mediana, recorte [.25,4], FP16."
 s=np.sqrt(np.asarray(diagH,'f8')+1e-12).astype('f');s/=max(float(np.median(s)),1e-8);return np.clip(s,.25,4).astype('f2').astype('f')
def rotar(X):
 X=np.ascontiguousarray(X,'f');A=np.empty_like(X);M.rotar(X.ctypes.data,A.ctypes.data,X.size//128,SIGN.ctypes.data);return A
def desrotar(A):
 A=np.ascontiguousarray(A,'f');X=np.empty_like(A);M.desrotar(A.ctypes.data,X.ctypes.data,A.size//128,SIGN.ctypes.data);return X
def rotarH(H):
 n=H.shape[0];G=n//128;X=(H.reshape(n*G,128)@ROT).reshape(n,n).T;return (X.reshape(n*G,128)@ROT).reshape(n,n)
def ldl(H,amort=.01):
 """H (+ amort*media(diag)) = U D U^T, U triangular superior unidad. Devuelve U, D."""
 H=np.array(H,'f8');n=len(H);d=np.arange(n);H[d,d]+=amort*H[d,d].mean()
 K=sl.cholesky(H[::-1,::-1],lower=True,overwrite_a=True,check_finite=False)[::-1,::-1]  # H = K K^T, K triangular superior
 p=np.diag(K).copy();return K/p[None,:],p*p
def cuantiza(W,b,H=None,modo='rejilla',amort=.01,diagH=None,dentro=True,refine=3,mse=False):
 """W: (m,n). H: Hessiana de entrada (n,n) o None = sin compensacion. diagH: energia por columna para la escala
 (solo modo rejilla; None = sin escala). modo: 'rejilla' (Hadamard+rejilla) o 'escalar' (cuadricula GPTQ).
 dentro=False: compensa solo entre grupos. Devuelve W reconstruida (f4), cargas por grupo (m,G,16b+2), escala (f4 o None)."""
 W=np.ascontiguousarray(W,'f');m,n=W.shape;G=n//128;assert n%128==0
 sc=None if diagH is None else escala_col(diagH);X=W if sc is None else np.ascontiguousarray(W*sc,'f')
 rej=modo=='rejilla';Z=rotar(X) if rej else X
 if H is not None:
  Hs=np.asarray(H,'f8') if sc is None else np.asarray(H,'f8')/np.outer(sc.astype('f8'),sc.astype('f8'))
  U,D=ldl(rotarH(Hs) if rej else Hs,amort);del Hs
 R=np.empty_like(Z);O=np.empty((m,G,16*b+2),'u1');lut=np.ascontiguousarray(ref.table(b),'f') if rej else None
 E=np.zeros((m,n),'f');I128=np.eye(128,dtype='f');uno=np.ones(128,'f')
 for g in range(G):
  a,z=g*128,g*128+128;T=Z[:,a:z];Ug,Dg=I128,uno
  if H is not None:
   Ub=U[a:z,a:z]
   if g:
    B=sl.solve_triangular(Ub.T,U[:a,a:z].T,lower=True,unit_diagonal=True,check_finite=False).T   # U_<g,g U_gg^-1
    T=T+E[:,:a]@np.ascontiguousarray(B,'f')
   if dentro:Ug=np.ascontiguousarray(Ub,'f');Dg=np.ascontiguousarray(D[a:z]/D[a:z].mean(),'f')
  T=np.ascontiguousarray(T,'f');r=np.empty((m,128),'f');o=np.empty((m,16*b+2),'u1')
  def f(k):
   i,j=k
   if rej:M.rejilla(T[i:j].ctypes.data,r[i:j].ctypes.data,j-i,b,Ug.ctypes.data,Dg.ctypes.data,lut.ctypes.data,o[i:j].ctypes.data,refine)
   else:M.escalar(T[i:j].ctypes.data,r[i:j].ctypes.data,j-i,b,Ug.ctypes.data,Dg.ctypes.data,o[i:j].ctypes.data,int(mse))
  list(POOL.map(f,_trozos(m)));R[:,a:z]=r;O[:,g]=o;E[:,a:z]=Z[:,a:z]-r
 return (reconstruye(O,b,sc,modo),O,sc)
def reconstruye(O,b,sc,modo):
 "Decodifica SOLO desde los bytes: decodificador original del proyecto (rejilla) o el de la cuadricula."
 m,G,k=O.shape;o=O.reshape(m*G,k);Y=np.empty((m*G,128),'f')
 def f(t):
  i,j=t
  if modo=='rejilla':Y[i:j]=ref.decode(o[i:j],b)
  else:
   s=o[i:j,:2].copy().view('<f2').astype('f');c=np.unpackbits(o[i:j,2:],axis=1,bitorder='little').reshape(-1,128,b)@(2**np.arange(b));Y[i:j]=(c-(1<<b)//2)*s
 for t in range(0,m*G,8192):f((t,min(t+8192,m*G)))
 Y=Y.reshape(m,G*128);return Y if sc is None else Y/sc
def error(W,Y,H):
 "tr(E H E^T) / tr(W H W^T)"
 E=(np.asarray(W,'f8')-Y);W=np.asarray(W,'f8');return float(np.einsum('ij,ij->',E@H,E)/np.einsum('ij,ij->',W@H,W))

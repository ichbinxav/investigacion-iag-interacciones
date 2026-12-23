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
def escala_col(diagH,W=None,regla='actual'):
 "La escala por columna del proyecto: raiz de la energia, / mediana, recorte [.25,4], FP16."
 # 'actual' = H_ii^(1/2) (proyecto). 'cuarta' = H_ii^(1/4). 'optima' = (H_ii/E_filas w_i^2)^(1/4): minimiza |wS|^2 tr(S^-1 H S^-1),
 # que es el error cuando Hadamard reparte el ruido por igual y este es proporcional a la energia del grupo escalado.
 s=np.sqrt(np.asarray(diagH,'f8')+1e-12).astype('f')
 if regla!='actual':s=np.sqrt(s)
 if regla=='optima':s=s/np.sqrt(np.sqrt(np.square(W,dtype='f8').mean(0)+1e-20)).astype('f')
 s/=max(float(np.median(s)),1e-8);return np.clip(s,.25,4).astype('f2').astype('f')
def rotar(X):
 X=np.ascontiguousarray(X,'f');A=np.empty_like(X);M.rotar(X.ctypes.data,A.ctypes.data,X.size//128,SIGN.ctypes.data);return A
def desrotar(A):
 A=np.ascontiguousarray(A,'f');X=np.empty_like(A);M.desrotar(A.ctypes.data,X.ctypes.data,A.size//128,SIGN.ctypes.data);return X
def rotarH(H):
 "En el sitio: H <- B^T H B con B = diag de bloques ROT. Memoria extra: un bloque de 128 filas."
 n=H.shape[0]
 for a in range(0,n,128):H[a:a+128]=(H[a:a+128].reshape(n,128)@ROT).reshape(128,n)
 for a in range(0,n,128):H[a:a+128]=ROT.T@H[a:a+128]
 return H
def ldl(H,amort=.01,propia=False):
 """H (+ amort*media(diag)) = U D U^T, U triangular superior unidad (f4). propia=True: H es una lista [H] que se vacia."""
 H=H.pop() if propia else np.array(H,'f8');d=np.arange(len(H));H[d,d]+=amort*H[d,d].mean()
 n=len(H)
 for i in range(0,n//2,64):                         # invierte filas y columnas en el sitio (n par)
  j=min(i+64,n//2);t=H[i:j].copy();H[i:j]=H[n-j:n-i][::-1,::-1];H[n-j:n-i]=t[::-1,::-1]
 F=H.T;del H                                        # simetrica: la traspuesta es la misma matriz en orden Fortran
 F=sl.cholesky(F,lower=True,overwrite_a=True,check_finite=False);K=F[::-1,::-1];p=np.diag(K).copy();F/=p[::-1][None,:];return K,p*p
def cuantiza(W,b,H=None,modo='rejilla',amort=.01,diagH=None,dentro=True,refine=3,mse=False,regla='actual'):
 """W: (m,n). H: Hessiana de entrada (n,n) o None = sin compensacion. diagH: energia por columna para la escala
 (solo modo rejilla; None = sin escala). modo: 'rejilla' (Hadamard+rejilla) o 'escalar' (cuadricula GPTQ).
 dentro=False: compensa solo entre grupos. Devuelve W reconstruida (f4), cargas por grupo (m,G,16b+2), escala (f4 o None)."""
 W=np.ascontiguousarray(W,'f');m,n=W.shape;G=n//128;assert n%128==0
 sc=None if diagH is None else escala_col(diagH,W,regla);X=W if sc is None else np.ascontiguousarray(W*sc,'f')
 rej=modo=='rejilla';Z=rotar(X) if rej else X
 if H is not None:
  Hs=np.array(H,'f8')
  if sc is not None:v=1/sc.astype('f8');Hs*=v[None,:];Hs*=v[:,None]
  if rej:rotarH(Hs)
  caja=[Hs];del Hs;U,D=ldl(caja,amort,propia=True)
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
 return (decodifica(O,b,sc,modo),O,sc)
M.decodifica.argtypes=[P,P,L,I,P,P,I]
def decodifica(O,b,sc,modo):
 "Decodificador rapido en C++, solo desde los bytes."
 m,G,k=O.shape;O=np.ascontiguousarray(O);Y=np.empty((m,G*128),'f');rej=modo=='rejilla';lut=np.ascontiguousarray(ref.table(b),'f')
 list(POOL.map(lambda t:M.decodifica(O[t[0]:t[1]].ctypes.data,Y[t[0]:t[1]].ctypes.data,(t[1]-t[0])*G,b,lut.ctypes.data,SIGN.ctypes.data,int(rej)),_trozos(m)))
 if sc is not None:Y/=sc
 return Y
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
 "tr(E H E^T) / tr(W H W^T), por tandas de filas"
 a=b=0.
 for i in range(0,len(W),512):
  w=np.asarray(W[i:i+512],'f8');e=w-Y[i:i+512]
  for j in range(0,len(H),512):h=np.asarray(H[j:j+512],'f8');a+=float(((e[:,j:j+512]@h)*e).sum());b+=float(((w[:,j:j+512]@h)*w).sum())
 return a/b

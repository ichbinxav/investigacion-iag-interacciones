"""Conversor EXL3 emulado (quantize_exl3: regularize + block_ldl(16) + ldlq + teselas). W en forma (salidas, entradas)."""
import ctypes as C,pathlib,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.linalg import hadamard,cholesky,solve_triangular
L=C.CDLL(str(pathlib.Path(__file__).resolve().parent/'libemula.so'));L.teselas.argtypes=[C.c_void_p,C.c_void_p,C.c_long,C.c_int];L.prepara();PO=ThreadPoolExecutor(3);HD=(hadamard(128)/128**.5).astype('f')
PE=[]
for t in range(32):
 r=(t%4)*2;c=t//4
 for d in(c,c+8):PE+=[q*16+d for q in(r,r+1,r+8,r+9)]
PE=np.array(PE);PI=np.argsort(PE)
def tes(x,K):
 x=np.ascontiguousarray(x,'f');y=np.empty_like(x);c=np.linspace(0,len(x),13).astype(int);list(PO.map(lambda q:L.teselas(x[q[0]:q[1]].ctypes.data,y[q[0]:q[1]].ctypes.data,int(q[1]-q[0]),K) if q[1]>q[0] else None,zip(c[:-1],c[1:])));return y
def hl(x):k,n=x.shape;return np.einsum('ij,gjn->gin',HD,x.reshape(-1,128,n),optimize=True).reshape(k,n)
def hr(x):k,n=x.shape;return (x.reshape(k,-1,128)@HD).reshape(k,n)
def fila(R,K):n=R.shape[1];t=R.reshape(16,n//16,16).transpose(1,0,2).reshape(-1,256)[:,PE];return tes(t,K)[:,PI].reshape(n//16,16,16).transpose(1,0,2).reshape(16,n)
def prepara_H(H,rng,sigma=.025):
 H=np.array(H,'f8');k=len(H);H[np.arange(k),np.arange(k)]+=sigma*np.diag(H).mean();s=np.sign(rng.standard_normal(k));H*=s[None];H*=s[:,None];B=HD.astype('f8')
 for a in range(0,k,128):H[:,a:a+128]=H[:,a:a+128]@B
 for a in range(0,k,128):H[a:a+128]=B@H[a:a+128]
 F=cholesky(H,lower=True,check_finite=False)
 for a in range(0,k,16):F[:,a:a+16]=solve_triangular(F[a:a+16,a:a+16].T,F[:,a:a+16].T,lower=False,check_finite=False).T
 return s,F.astype('f')
def convierte(W,H,K,semilla=0,sigma=.025,prep=None):
 rng=np.random.default_rng(semilla);w=np.array(W.T,'f');k,n=w.shape;su,F=prep or (prepara_H(H,rng,sigma) if H is not None else (np.sign(rng.standard_normal(k)),None))
 sv=np.sign(rng.standard_normal(n)).astype('f');o=np.sqrt(np.square(w).mean(0));sv=sv*(o/o.mean());w=hr(w/sv[None]);i=np.sqrt(np.square(w).mean(1));su=(su*i/-1.24371088).astype('f');w=hl(w/su[:,None])
 T=[]
 for a in range(max(k//16,n//16)):
  for q in range(3):r=(a%(k//16))*16;c=((a+q)%(n//16))*16;T.append(w[r:r+16,c:c+16].reshape(-1)[PE])
 T=np.array(T,'f');f=lambda s:float(np.square(tes(T*np.float32(s),K)/s-T).mean());z=2-(1+5**.5)/2;a,b=.1,1.9;x1,x2=a+z*(b-a),b-z*(b-a);f1,f2=f(x1),f(x2)
 while b-a>.01:
  if f1<f2:b,x2,f2=x2,x1,f1;x1=a+z*(b-a);f1=f(x1)
  else:a,x1,f1=x1,x2,f2;x2=b-z*(b-a);f2=f(x2)
 g=(a+b)/2;w*=np.float32(g);su=su/np.float32(g);Q=np.zeros_like(w);E=np.zeros_like(w)
 for r in range(k-16,-1,-16):
  t=w[r:r+16]+(F[r+16:,r:r+16].T@E[r+16:] if F is not None and r+16<k else 0);Q[r:r+16]=fila(t,K);E[r:r+16]=w[r:r+16]-Q[r:r+16]
 return np.ascontiguousarray((hr(hl(Q)*su.astype('f2').astype('f')[:,None])*sv.astype('f2').astype('f')[None]).T),g

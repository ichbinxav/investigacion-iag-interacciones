import sys;sys.dont_write_bytecode=True;import pathlib;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)]
import numpy as np,ctypes as C,lib as B
TB=np.load(B.E64/'tablas64.npz');R=C.CDLL(str(B.E64/'libmotor64.so'));P=C.c_void_p;I=C.c_int;R.rejillaS.argtypes=[P,P,I,I,I,P,P,P,P,I]
g=np.random.default_rng(7);X=g.normal(size=(2000,128)).astype('f')@np.diag(np.exp(g.normal(0,.3,128))).astype('f');M=g.normal(size=(300,128))*np.exp(-np.arange(128)/40);U,D=B.ldl(M.T@M/300,.01);U,D=B.f4(U),B.f4(D/D.mean())
for b in(3,4):
 T=B.f4(TB[f'b{b}_v6']);r=np.empty_like(X);o=np.empty((2000,16*b+2),'u1');X=B.f4(X);R.rejillaS(X.ctypes.data,r.ctypes.data,2000,b,6,U.ctypes.data,D.ctypes.data,T.ctypes.data,o.ctypes.data,3)
 y,c,e,(s0,_),_=B.cod(X,b,6,1,T,U,D);k=np.unpackbits(o[:,2:],axis=1,bitorder='little').reshape(-1,128,b)@(2**np.arange(b));d,_=B.decod(c,b,6,1,T,e,s0)
 print(b,'bits: grupos con codigos identicos a motor64 %.2f%%, dif max pesos %.1e, decodificador aparte %.1e'%(100*(k==c).all(1).mean(),abs(r-y).max(),abs(d-y).max()))

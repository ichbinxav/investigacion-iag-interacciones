"""Gaussiana pura, escala fija optima: cuanto cuesta reiniciar la rejilla cada 128 pesos."""
import sys,time,pathlib;A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A));src=(A/'r2_exl3emu.py').read_text().split("if __name__")[0].replace("b=int(sys.argv[1]);ms=sys.argv[2].split(',');w=P.capa(0);",'');exec(src)
import ctypes as C;L=C.CDLL(str(A/'liblargo.so'));L.largo.restype=C.c_double;L.largo.argtypes=[C.c_void_p,C.c_long,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_float]
X.L.tabla.argtypes=[C.c_void_p];T=np.empty(65536,'f');X.L.tabla(T.ctypes.data);z=np.random.default_rng(9).standard_normal(896*60).astype('f')
for b in(3,4):
 for nom,tb,v,sh,es in(('64 estados',K.TB[f'b{b}_v6'],6,1,(.94,.97,1.,1.03)),('ventana 16 bits',T,16-b,b,(.85,.88,.91,.94))):
  r=[]
  for n in(128,896):
   f=lambda q:L.largo(z.ctypes.data,len(z)//n,n,b,v,sh,tb.ctypes.data,q);r.append(min(X.PO.map(f,es)))
  print(b,nom,'reinicio cada 128: %.6f; cada 896: %.6f; razon %.3f'%(*r,r[1]/r[0]),round(time.time()-T0),flush=True)

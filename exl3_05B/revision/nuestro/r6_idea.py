"""Idea de mejora: misma compensacion y mismos bytes, rejilla ancha (2^(16-b) estados). Mide error ponderado reservado (ensayo), nunca el examen."""
import sys,time,pathlib;A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A));src=(A/'r2_exl3emu.py').read_text().split("if __name__")[0].replace("ms=sys.argv[2].split(',');w=P.capa(0);",'');exec(src)
import ctypes as C,comp,scipy.linalg as sl
Lb=C.CDLL(str(A/'libamplia.so'));Lb.amplia.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int]+[C.c_void_p]*3+[C.c_int,C.c_float]
T=np.empty(65536,'f');X.L.tabla.argtypes=[C.c_void_p];X.L.tabla(T.ctypes.data);INI=1/1.1
def ancha(W,b,H=None,amort=.01,refine=2):
 m,n=W.shape;Z=comp.rotar(np.ascontiguousarray(W,'f'));E=np.zeros((m,n),'f');R=np.empty((m,n),'f')
 if H is not None:U,D=comp.ldl([comp.rotarH(np.array(H,'f8'))],amort,propia=True)
 for g in range(n//128):
  a,z=g*128,g*128+128;x=Z[:,a:z];Ug,Dg=np.eye(128,dtype='f'),np.ones(128,'f')
  if H is not None:
   Ub=U[a:z,a:z]
   if g:x=x+E[:,:a]@sl.solve_triangular(Ub.T,U[:a,a:z].T,lower=True,unit_diagonal=True).T.astype('f')
   Ug=np.ascontiguousarray(Ub,'f');Dg=np.ascontiguousarray(D[a:z]/D[a:z].mean(),'f')
  x=np.ascontiguousarray(x,'f');r=np.empty((m,128),'f');c=np.linspace(0,m,19).astype(int)
  list(comp.POOL.map(lambda q:Lb.amplia(x[q[0]:q[1]].ctypes.data,r[q[0]:q[1]].ctypes.data,int(q[1]-q[0]),b,Ug.ctypes.data,Dg.ctypes.data,T.ctypes.data,refine,INI),zip(c[:-1],c[1:])));R[:,a:z]=r;E[:,a:z]=Z[:,a:z]-r
 return comp.desrotar(R)
z=np.random.default_rng(4).standard_normal((900,128)).astype('f');u,v=s(z,K.cuantiza(z,b)[0]),s(z,ancha(z,b));print(b,'gaussiana: 64 estados %.6f, ancha %.6f, razon %.3f'%(u,v,v/u),round(time.time()-T0),flush=True)
for q in sys.argv[2].split(','):
 i,m=q.split('.');g=dict(q='q',k='q',v='q',o='o',u='m',g='m')[m];n={'q':'self_attn.q_proj','k':'self_attn.k_proj','v':'self_attn.v_proj','o':'self_attn.o_proj','g':'mlp.gate_proj','u':'mlp.up_proj'}[m]
 Hc,He=[np.load(f'{TMP}H{i}_{g}_{c}.npy') for c in('cal','ens')];W=np.ascontiguousarray(P.T(f'model.layers.{i}.{n}.weight').numpy())[:256]
 a=K.cuantiza(W,b,H=Hc)[0];c=ancha(W,b,H=Hc);f=lambda Y:np.array([s(W,Y),e(W,Y,Hc),e(W,Y,He)]);print(b,q,'(hasta 256 filas) ancha/64 estados: simple %.3f, pond. cal %.3f, pond. ensayo %.3f'%tuple(f(c)/f(a)),round(time.time()-T0),flush=True)

"""Repasos: tras la pasada de compensacion, cada grupo de 128 se vuelve a codificar con TODOS los demas grupos fijos.
Mismos bytes y mismo decodificador que compn (4 estados) o comps (64). Solo se acepta el grupo nuevo, fila a fila, si baja el error ponderado de calibracion."""
import numpy as np,scipy.linalg as sl,comp,comp64
def _udu(A):
 F=np.linalg.cholesky(A[::-1,::-1]);K=F[::-1,::-1];p=np.diag(K).copy();return K/p[None,:],p*p
def codifica(X,U,D,b,est,refine=3):
 m=len(X);X=np.ascontiguousarray(X,'f');r=np.empty((m,128),'f');o=np.empty((m,16*b+2),'u1');U=np.ascontiguousarray(U,'f');D=np.ascontiguousarray(D/D.mean(),'f')
 if est==4:lut=np.ascontiguousarray(comp.ref.table(b),'f');comp.M.rejilla(X.ctypes.data,r.ctypes.data,m,b,U.ctypes.data,D.ctypes.data,lut.ctypes.data,o.ctypes.data,refine)
 else:t=comp64.TB[f'b{b}_v6'];comp64.L.rejillaS(X.ctypes.data,r.ctypes.data,m,b,6,U.ctypes.data,D.ctypes.data,t.ctypes.data,o.ctypes.data,refine)
 return r,o
def decodifica(O,b,est):return comp.decodifica(O,b,None,'rejilla') if est==4 else comp64.decodifica(O,b)
def cuantiza(W,b,H,est=4,pasadas=2,amort=.01,cada=None):
 W=np.ascontiguousarray(W,'f');m,n=W.shape;G=n//128
 O=(comp.cuantiza(W,b,H=H,amort=amort) if est==4 else comp64.cuantiza(W,b,H,amort=amort))[1].copy()
 Z=comp.rotar(W);E=(Z-comp.rotar(decodifica(O,b,est))).astype('f8')
 Hs=comp.rotarH(np.array(H,'f8'));d=np.arange(n);Hs[d,d]+=amort*Hs[d,d].mean()
 if cada:cada(0,O)
 for t in range(pasadas):
  for g in range(G):
   a,z=g*128,g*128+128;A=Hs[a:z,a:z];C=E@Hs[:,a:z]-E[:,a:z]@A;X=(Z[:,a:z]+np.linalg.solve(A,C.T).T).astype('f')
   U,D=_udu(A);r,o=codifica(X,U,D,b,est);e1=Z[:,a:z].astype('f8')-r;e0=E[:,a:z];f=lambda e:((e@A)*e).sum(1)+2*(e*C).sum(1)
   k=f(e1)<f(e0);O[k,g]=o[k];E[k,a:z]=e1[k]
  if cada:cada(t+1,O)
 return decodifica(O,b,est),O,None
def gptq_ajustado(W,b,H,amort=.01,vueltas=3):
 "GPTQ propio (simetrico, grupos de 128, mismos bytes) al que se le da el mismo reajuste de escala por minimos cuadrados que ya tenia la rejilla."
 W=np.ascontiguousarray(W,'f');m,n=W.shape;U,D=comp.ldl([np.array(H,'f8')],amort,propia=True);E=np.zeros((m,n));O=np.empty((m,n//128,16*b+2),'u1');L=1<<b
 for a in range(0,n,128):
  z=a+128;Ub=U[a:z,a:z];X=W[:,a:z].astype('f8')
  if a:X=X+E[:,:a]@sl.solve_triangular(Ub.T,U[:a,a:z].T,lower=True,unit_diagonal=True).T
  Xf=np.ascontiguousarray(X,'f');r=np.empty((m,128),'f');o=np.empty((m,16*b+2),'u1');Uf=np.ascontiguousarray(Ub,'f');Df=np.ascontiguousarray(D[a:z]/D[a:z].mean(),'f')
  comp.M.escalar(Xf.ctypes.data,r.ctypes.data,m,b,Uf.ctypes.data,Df.ctypes.data,o.ctypes.data,1)
  A=(Ub*D[a:z])@Ub.T;f=lambda e:((e@A)*e).sum(1);s=o[:,:2].copy().view('<f2')[:,0].astype('f8');q=np.rint(r/np.where(s>0,s,1)[:,None]);best=f(X-r);bs,bq,br=s.copy(),q.copy(),r.astype('f8')
  for v in range(vueltas):
   s=np.maximum(((X@A)*q).sum(1)/np.maximum(((q@A)*q).sum(1),1e-30),1e-7).astype('f2').astype('f8');w=X.copy();q=np.empty_like(X)
   for i in range(128):
    q[:,i]=np.clip(np.rint(w[:,i]/s),-(L//2),L//2-1)
    if i<127:w[:,i+1:]+=np.outer(X[:,i]-q[:,i]*s,Ub[i,i+1:])
   rr=q*s[:,None];c=f(X-rr);k=c<best;best[k]=c[k];bs[k]=s[k];bq[k]=q[k];br[k]=rr[k]
  E[:,a:z]=W[:,a:z]-br;c=(bq+L//2).astype('u1');O[:,a//128,:2]=bs.astype('<f2')[:,None].view('u1').reshape(m,2);O[:,a//128,2:]=np.packbits(((c[...,None]>>np.arange(b))&1).astype('u1').reshape(m,-1),axis=1,bitorder='little')
 return comp.decodifica(O,b,None,'escalar'),O,None

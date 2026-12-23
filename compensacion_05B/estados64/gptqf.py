"""GPTQ reforzado: asimetrico, grupos de 128 fijos, escala y cero por busqueda ponderada con diag(H), orden de activacion (columnas de mas a menos energia) y compensacion LDL completa.
Bytes por grupo: FP16 de escala + 1 byte de cero + 128 codigos de b bits (el cero cabria en 4 bits)."""
import numpy as np,scipy.linalg as sl,comp
def cuantiza(W,b,H,amort=.01,pesos='diag',orden=True):
 W=np.ascontiguousarray(W,'f');m,n=W.shape;G=n//128;N=(1<<b)-1;d=np.diag(H).astype('f');X=W.reshape(m,G,128);h=(d/max(d.mean(),1e-30));h=(np.ones_like(h) if pesos=='plano' else np.minimum(h,10*np.median(h)) if pesos=='corte' else h).reshape(1,G,128)
 mx=np.maximum(X.max(2),0);mn=np.minimum(X.min(2),0);best=np.full((m,G),np.inf,'f');S=np.ones((m,G),'f');Z=np.zeros((m,G),'f')
 for ka in np.linspace(1,.6,9):
  for kb in np.linspace(1,.6,9):
   s=((mx*ka-mn*kb)/N).astype('f2').astype('f');s=np.where(s>0,s,1e-7).astype('f');z=np.clip(np.rint(-mn*kb/s),0,N);q=np.clip(np.rint(X/s[...,None])+z[...,None],0,N);e=(h*(X-(q-z[...,None])*s[...,None])**2).sum(2);u=e<best;best[u]=e[u];S[u]=s[u];Z[u]=z[u]
 S=S.astype('f2').astype('f');p=np.argsort(-d,kind='stable') if orden else np.arange(n);Hp=np.asarray(H,'f8')[np.ix_(p,p)];caja=[Hp];del Hp;U,D=comp.ldl(caja,amort,propia=True);Wp=W[:,p];Sg,Zg=S[:,p//128],Z[:,p//128];E=np.zeros((m,n),'f');Q=np.empty((m,n),'u1')
 for a in range(0,n,128):
  z=a+128;Ub=U[a:z,a:z];T=Wp[:,a:z]
  if a:B=sl.solve_triangular(Ub.T,U[:a,a:z].T,lower=True,unit_diagonal=True,check_finite=False).T;T=T+E[:,:a]@np.ascontiguousarray(B,'f')
  w=np.asfortranarray(T,'f').copy(order='F');Uf=Ub.astype('f')
  for i in range(128):
   s,zz=Sg[:,a+i],Zg[:,a+i];q=np.clip(np.rint(w[:,i]/s)+zz,0,N);y=(q-zz)*s;Q[:,a+i]=q
   if i<127:w[:,i+1:]+=np.outer(T[:,i]-y,Uf[i,i+1:])
   E[:,a+i]=Wp[:,a+i]-y
 inv=np.empty(n,int);inv[p]=np.arange(n);Q=Q[:,inv].reshape(m,G,128);O=np.empty((m,G,16*b+3),'u1');O[:,:,:2]=S.astype('<f2')[...,None].view('u1').reshape(m,G,2);O[:,:,2]=Z.astype('u1')
 O[:,:,3:]=np.packbits(((Q[...,None]>>np.arange(b))&1).astype('u1').reshape(m,G,128*b),axis=2,bitorder='little');return decodifica(O,b),O,None
def decodifica(O,b):
 m,G,_=O.shape;s=O[:,:,:2].copy().view('<f2').astype('f');Y=np.empty((m,G*128),'f')
 for i in range(0,m,512):o=O[i:i+512];q=np.unpackbits(o[:,:,3:],axis=2,bitorder='little').reshape(len(o),G,128,b)@(1<<np.arange(b));Y[i:i+512]=((q-o[:,:,2:3].astype(int))*s[i:i+512]).reshape(len(o),-1)
 return Y
CUENTA={}
def mejor(W,b,H):
 "Por matriz, el de menor error ponderado en calibracion entre: GPTQ propio (simetrico, 16b+2 bytes por grupo) y asimetrico con orden, con pesos 'diag' o 'corte' (16b+3)."
 g=None
 for q in('propio','diag','corte'):
  try:Y,O,_=comp.cuantiza(W,b,H=H,modo='escalar',mse=True) if q=='propio' else cuantiza(W,b,H,pesos=q)
  except np.linalg.LinAlgError:CUENTA['fallo '+q]=CUENTA.get('fallo '+q,0)+1;continue
  if not np.isfinite(Y).all():CUENTA['no finito '+q]=CUENTA.get('no finito '+q,0)+1;continue
  e=comp.error(W,Y,H)
  if g is None or e<g[0]:g=(e,q,Y,O)
 CUENTA[g[1]]=CUENTA.get(g[1],0)+1;return g[2],g[3],None
def lee(O,b):return comp.decodifica(O,b,None,'escalar') if O.shape[2]==16*b+2 else decodifica(O,b)

import sys,time;sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib');sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import numpy as np,comp,weights
st=weights.ST(weights.BASE);rng=np.random.default_rng(0)
W=st.get('model.layers.12.self_attn.q_proj.weight');n=W.shape[1];dg=rng.lognormal(0,1,n)
for b in (2,3,4):
 sc=comp.escala_col(dg);y,o=comp.ref.encode(np.ascontiguousarray(W*sc),b);y0=y.reshape(W.shape)/sc
 t=time.time();Y0,O0,_=comp.cuantiza(W,b,None,diagH=dg);t0=time.time()-t
 # identidad en el dominio escalado: H = diag(sc^2) -> S^-1 H S^-1 = I
 t=time.time();Y1,O1,_=comp.cuantiza(W,b,np.diag(sc.astype('f8')**2),diagH=dg);t1=time.time()-t
 for nom,O,Y in(('sin H',O0,Y0),('H=I',O1,Y1)):
  print(b,nom,'grupos con bytes identicos: %.5f'%(O.reshape(o.shape)==o).all(1).mean(),'difieren',int((~(O.reshape(o.shape)==o).all(1)).sum()),'ECM rel',np.square(W-Y).sum()/np.square(W-y0).sum()-1,'dif max',np.abs(Y-y0).max(),'s',round(t0,2),round(t1,2))
# H sintetica correlacionada: comprueba la identidad LDL y la mejora
A=rng.normal(size=(n,n))*np.exp(-np.arange(n)/200)[:,None];H=A.T@A/n+.01*np.eye(n)
U,D=comp.ldl(H,0);print('LDL residuo',np.abs((U*D)@U.T-H).max()/np.abs(H).max());Q=comp.rotarH(np.eye(n));print('rotacion ortonormal',np.abs(Q-np.eye(n)).max())
X=W[:4].astype('f8');Z=comp.rotar(X.astype('f')).astype('f8')/np.sqrt(128);print('forma cuadratica invariante',np.trace(X@H@X.T)/np.trace(Z@comp.rotarH(H)@Z.T)-1)
for b in(2,3,4):
 for nom,k in(('codec',dict(diagH=np.diag(H))),('codec entre grupos',dict(diagH=np.diag(H),H=H,dentro=False)),('codec completo',dict(diagH=np.diag(H),H=H)),('RTN',dict(modo='escalar')),('GPTQ minmax',dict(modo='escalar',H=H)),('GPTQ mse',dict(modo='escalar',H=H,mse=True))):
  print(b,nom,'%.5f'%comp.error(W,comp.cuantiza(W,b,**k)[0],H))

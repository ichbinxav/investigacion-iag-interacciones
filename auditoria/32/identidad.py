"Rehace prueba_unidad.py (H=I) y localiza los grupos que difieren del codec actual"
import sys;import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import numpy as np,comp,weights
st=weights.ST(weights.BASE);rng=np.random.default_rng(0);W=st.get('model.layers.12.self_attn.q_proj.weight');n=896;dg=rng.lognormal(0,1,n);sc=comp.escala_col(dg);X=np.ascontiguousarray(W*sc,'f')
for b in(2,3,4):
 y,o=comp.ref.encode(X,b);O=comp.cuantiza(W,b,None,diagH=dg)[1].reshape(o.shape);O1=comp.cuantiza(W,b,np.diag(sc.astype('f8')**2),diagH=dg)[1].reshape(o.shape)
 i=np.flatnonzero((O!=o).any(1));print(b,'sin H difieren',i,'H=I difieren',np.flatnonzero((O1!=o).any(1)))
 for g in i:
  x=X.reshape(-1,128)[g];a=comp.rotar(x[None])[0];xs=x*comp.SIGN;s1=s2=np.float32(0)
  for v in xs:s1=np.float32(s1+np.float32(v*v))
  for v in a:s2=np.float32(s2+np.float32(v*v))
  s2=np.float32(s2/128);r=[np.float16(np.sqrt(s)) for s in(s1,s2)];ex=np.sqrt((x.astype('f8')**2).sum());e=lambda Y:((x-comp.ref.decode(Y[g:g+1],b)[0])**2).sum()/(x**2).sum()
  print('  grupo',g,'raiz exacta %.8f'%ex,'escala inicial codec/nuevo',r[0],r[1],'escala final',o[g,:2].copy().view('<f2')[0],O[g,:2].copy().view('<f2')[0],'error codec %.6f nuevo %.6f'%(e(o),e(O)))

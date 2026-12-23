"cierre circular con error arrastrado: el decodificador aparte reproduce los pesos y el estado final es el inicial"
import sys;sys.dont_write_bytecode=True;import pathlib;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)]
import numpy as np,lib as B
X=np.random.default_rng(7).normal(size=(40,128)).astype('f');U=B.f4(np.triu(np.random.default_rng(1).normal(0,.05,(128,128)),1)+np.eye(128));TB=np.load(B.E64/'tablas64.npz')
for b in(3,4):
 for n,v,r,T,s in(('64',6,1,TB[f'b{b}_v6'],1.),('mcg',16-b,b,B.mcg(),.8)):
  X_=X if n=='64' else X[:8]
  for co in(0,2):
   y,c,e,(s0,s1),_=B.cod(X_,b,v,r,T,U,esc=np.full(len(X_),s),modo=0,ref=0,cola=co);d,f=B.decod(c,b,v,r,T,e,s0);print(b,n,'cola',co,'error con U %.5f'%np.square((X_-y)@U).mean(),'decod',abs(d-y).max(),'cierra',(f==s0).all())

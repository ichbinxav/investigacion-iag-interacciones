import sys;sys.dont_write_bytecode=True;import pathlib,time;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)]
import numpy as np,lib as B
X=np.random.default_rng(7).normal(size=(4,128)).astype('f');T=B.mcg();U=np.triu(np.random.default_rng(1).normal(0,.05,(128,128)),1)+np.eye(128)
for b in(3,4):
 for fb in(False,True):
  for co in(0,1):
   if co and fb:continue
   t=time.time();y,c,e,(s0,_),_=B.cod(X,b,16-b,b,T,U if fb else None,esc=np.full(4,.8),fb=fb,modo=0,ref=0,cola=co);d,s1=B.decod(c,b,16-b,b,T,e,s0);np.save(f'/private/tmp/claude-501/s/042050857586/scratchpad/ac_{sys.argv[1]}_{b}{int(fb)}{co}.npy',c)
   print(b,fb,co,'error %.5f'%np.square((X-y)@U if fb else X-y).mean(),'decodificador',abs(d-y).max(),'cierre circular',(s0==s1).all() if co else '-',round(time.time()-t,2))

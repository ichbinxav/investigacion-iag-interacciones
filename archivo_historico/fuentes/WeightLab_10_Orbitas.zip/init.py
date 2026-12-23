from vocab import *
from paths import src,out
if __name__=='__main__':
 for i in range(19):wait(out/f'E{i}.e8')
 X=read_emb(tokens()[:,:-1])
 print(X.shape,np.linalg.norm(X[1]-X[0])/np.linalg.norm(X[0]))
 np.save(out/'init.npy',X)
 if '--clean' in sys.argv:
  for i in range(19):
   p=src/f'E{i}'
   if not p.is_symlink():p.unlink()

import sys,time,resource;sys.dont_write_bytecode=True
S='/private/tmp/claude-501/s/042050857586/scratchpad/';sys.path[:0]=[S+'compensacion/lib']
import numpy as np,scipy,scipy.linalg as sl,comp
from concurrent.futures import ThreadPoolExecutor
comp.POOL=ThreadPoolExecutor(2)
rss=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20
print('numpy',np.__version__,'scipy',scipy.__version__,'blas',np.show_config(mode='dicts')['Build Dependencies']['blas']['name'],flush=True)
r=np.random.default_rng(0)
for n in(1024,2048,3584,4864):
 A=r.normal(size=(n//4,n)).astype('f');H=(A.T@A)/len(A);del A;H[np.arange(n),np.arange(n)]+=.1
 b0=rss();t=time.time();Hs=comp.rotarH(np.array(H,'f8'));t1=time.time()-t;c=[Hs];del Hs;t=time.time();U,D=comp.ldl(c,.01,propia=True);t2=time.time()-t
 G=n//128;t=time.time()
 for g in range(1,G):
  a,z=g*128,g*128+128;B=sl.solve_triangular(U[a:z,a:z].T,U[:a,a:z].T,lower=True,unit_diagonal=True,check_finite=False).T
 t3=time.time()-t;m=512;E=np.zeros((m,n),'f');t=time.time()
 for g in range(1,G):
  a=g*128;B=np.zeros((a,128),'f');E[:,:a]@B
 t4=time.time()-t
 print(f'n={n} rotarH {t1:.2f}s ldl {t2:.2f}s ({n**3/3/t2/1e9:.0f} GF/s) triangulares {t3:.2f}s propag(m=512) {t4:.2f}s ({m*n*n/t4/1e9:.0f} GF/s) RSS max {rss():.0f} MB (antes {b0:.0f}); H f4 {H.nbytes/1e6:.0f} MB',flush=True)
 del H,U,D,E

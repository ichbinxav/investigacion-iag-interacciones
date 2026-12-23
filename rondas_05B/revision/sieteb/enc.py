import sys,time,resource;sys.dont_write_bytecode=True
S='/private/tmp/claude-501/s/042050857586/scratchpad/';B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/estados64';sys.path[:0]=[B,S+'compensacion/lib']
import numpy as np,comp
from concurrent.futures import ThreadPoolExecutor
comp.POOL=ThreadPoolExecutor(2);comp.HILOS=2
import comp64 as K
r=np.random.default_rng(0);n=896;m=512
C=r.normal(size=(2*n,n));C=C@np.diag(np.linspace(.2,2,n));H=(C.T@C/len(C)).astype('f');W=(r.normal(size=(m,n))*.02).astype('f')
for b in(3,4):
 t=time.time();Y,O,_=K.cuantiza(W,b,H);t=time.time()-t;t2=time.time();K.decodifica(O,b);t2=time.time()-t2
 g=m*n//128;print(f'b={b} {g} grupos {t:.2f}s = {t/g*1e3:.3f} ms/grupo con 2 hilos; bits/peso {O.nbytes*8/W.size:.4f}; decodificar {t2/g*1e6:.1f} us/grupo; error {comp.error(W,Y,H):.5f}',flush=True)
print('RSS',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20),'MB')

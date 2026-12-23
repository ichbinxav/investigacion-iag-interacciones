import sys,time,os
os.environ['VECLIB_MAXIMUM_THREADS']='2'
A='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/estados64'
sys.path[:0]=[A];import numpy as np,comp64 as K,comp,vq
from concurrent.futures import ThreadPoolExecutor
comp.HILOS=2;comp.POOL=ThreadPoolExecutor(2)
x=np.random.default_rng(11).normal(0,1,128*1500).astype('f');t=time.time();T5,h=vq.aprende(5,6,1,vq.tabla_tcq(5,6),x,it=12);print('tabla 5 bits: dist',h[0]/x.size,h[-1]/x.size,round(time.time()-t,1),'s')
g=np.random.default_rng(5);n=896;Q=g.normal(size=(n,n))*np.exp(-np.arange(n)/200)[None];H=Q@Q.T/n+.01*np.eye(n);W=g.normal(size=(96,n)).astype('f')*.02
for b in(2,3,4,5):
  T=T5 if b==5 else K.TB[f'b{b}_v6'];t=time.time();Y,O,_=K.cuantiza(W,b,H=H,T=T);s=time.time()-t;Y2=vq.decodifica(O.reshape(-1,O.shape[2]),b,6,1,T,0).reshape(Y.shape)
  print(b,'bits bytes/grupo',O.shape[2],'error ponderado %.3e'%comp.error(W,Y,H),'decodificador aparte',float(abs(Y-Y2).max()/abs(Y).max()),'s %.2f'%s)
import resource;print('RSS max MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)

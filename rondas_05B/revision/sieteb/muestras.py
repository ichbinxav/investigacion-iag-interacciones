"""Efecto de fichas/dimension: H de calibracion simulada con N muestras gaussianas de covariancia Hr (real, 0.5B, reservada); error medido con Hr exacta."""
import sys,time,resource,warnings;sys.dont_write_bytecode=True;warnings.filterwarnings('ignore')
S='/private/tmp/claude-501/s/042050857586/scratchpad/';B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/estados64';sys.path[:0]=[B,S+'compensacion/lib',S+'codec']
import numpy as np,scipy.linalg as sl,comp
from concurrent.futures import ThreadPoolExecutor
comp.POOL=ThreadPoolExecutor(2);comp.HILOS=2
import comp64 as K,gptqf as F,weights
st=weights.ST(weights.BASE);T0=time.time()
for i,m in((6,'mlp.up_proj'),(12,'self_attn.q_proj')):
 W=np.ascontiguousarray(st.get(f'model.layers.{i}.{m}.weight'),'f')[:128];Hr=np.load(S+f'compensacion/capt/{i}_{m}_res.npy').astype('f8');n=len(Hr)
 w,V=np.linalg.eigh(Hr);R=(V*np.sqrt(np.clip(w,0,None))).astype('f');rng=np.random.default_rng(3)
 for ratio in(3.46,6.92,13.8,55.,None):
  if ratio is None:H=Hr.astype('f')
  else:
   N=int(ratio*n);X=rng.normal(size=(N,n)).astype('f')@R.T;H=(X.T@X/N).astype('f');del X
  c=comp.error(W,K.cuantiza(W,4,H)[0],Hr);c3=comp.error(W,K.cuantiza(W,3,H)[0],Hr);g=comp.error(W,F.mejor(W,4,H)[0],Hr);c5=comp.error(W,K.cuantiza(W,4,H,amort=.1)[0],Hr)
  print(f'{i}.{m} fichas/dim {ratio or "inf"} | 64est 4b {c:.6f} | 64est 4b amort .1 {c5:.6f} | gptqf4 {g:.6f} | razon {c/g:.3f} | 64est 3b {c3:.6f} | {time.time()-T0:.0f}s',flush=True)
print('RSS',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20),'MB')

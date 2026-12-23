import re,pathlib,sys,time;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=['/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib']
import numpy as np,torch,modelo as M,ligero as G
s=(A/'brazo_x.py').read_text();exec(s[s.index('class Gram'):s.index('lee=lambda')])
torch.manual_seed(0);e=[torch.randn(512,4864,device='mps')*torch.rand(4864,device='mps') for _ in range(40)]
for n in(896,4864):
 r=[]
 for C in(G.Gram,Gram):
  Q=C(n);torch.mps.synchronize();t=time.time();[Q.suma(x[:,:n]) for x in e];torch.mps.synchronize();t=time.time()-t;r.append(Q.saca(100));print(n,C.__module__,'%.2f s'%t)
 print('dif relativa max %.1e; simetrica %s'%(abs(r[0]-r[1]).max()/abs(r[0]).max(),np.allclose(r[1],r[1].T,rtol=1e-4,atol=1e-3)))

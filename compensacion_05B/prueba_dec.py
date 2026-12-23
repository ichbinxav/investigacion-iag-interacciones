import sys,time,warnings;warnings.filterwarnings('ignore');R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/';sys.path.insert(0,R+'lib');sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import numpy as np,comp,weights
W=weights.ST(weights.BASE).get('model.layers.12.self_attn.q_proj.weight');H=np.load(R+'capt/12_self_attn.q_proj_cal.npy')
for b in(2,3,4):
 for modo in('rejilla','escalar'):
  Y,O,sc=comp.cuantiza(W,b,H=H,diagH=np.diag(H) if modo=='rejilla' else None,modo=modo);Z=comp.reconstruye(O,b,sc,modo);print(b,modo,'dif max frente al decodificador original',np.abs(Y-Z).max(),'max',np.abs(Y).max())

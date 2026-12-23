"Repasos: decodificador original del proyecto, bytes, y error de calibracion que nunca sube (H sintetica correlacionada, q_proj capa 12)"
import sys;import os;T=os.environ['AUD32'];sys.path[:0]=[T+'/x/lib',T+'/codec']
import numpy as np,comp,weights,repaso
W=weights.ST(weights.BASE).get('model.layers.12.self_attn.q_proj.weight')[:128];r=np.random.default_rng(0);A=r.normal(size=(4000,896))@(r.normal(size=(896,896))*np.exp(-np.arange(896)/150)[:,None]);H=A.T@A/4000
for b in(2,3,4):
 E=[];Y,O,_=repaso.cuantiza(W,b,H,4,2,cada=lambda n,o:E.append(comp.error(W,repaso.decodifica(o,b,4),H)));O0=comp.cuantiza(W,b,H=H)[1];print(b,'error',np.round(E,6),'bytes',O.nbytes==O0.nbytes,'decodificador original dif max',abs(comp.reconstruye(O,b,None,'rejilla')-Y).max()/abs(Y).max());assert E[0]>=E[1]>=E[2]

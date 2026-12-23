import sys,torch,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'out/WeightLab_22_UNIFIED'))
from codec import decode;import cargador22 as c;decode=c.decode_exacto
for d in sys.argv[1:]:
 d=Path(d);m,sd,f=c.carga(d/'model.wl22',decode);o=torch.load(d/'reconstruido.pt');tot=dif=0;mx=0.
 for n,w in sd.items():
  a=o[n].float();b=w.float();tot+=a.numel();dif+=int((a!=b).sum());mx=max(mx,float((a-b).abs().max()/a.abs().max()))
 print(d.name,'tensores',len(sd),'pesos distintos',dif,'de',tot,'| diferencia maxima / maximo del tensor %.2e'%mx)

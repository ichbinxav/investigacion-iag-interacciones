from pathlib import Path
import numpy as np,sys,os,time,json
base=Path.cwd();iv=base.parent/'interacciones_cero_iv'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iv)]
os.chdir(sys.argv[1])
from model import Model
from modelo import Red
m=Model(70,'safe');red=Red(m)
W=np.vstack([w for _,w in m.stream('embed_out.weight')])
sys.path.insert(0,str(base.parent/'interacciones_cero_iii'))

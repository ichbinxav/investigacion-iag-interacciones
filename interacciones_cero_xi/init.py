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
from formato import decode
start=time.perf_counter()
u,q,mta,sums,h=decode(Path(os.environ.get('IC03',base.parent/'interacciones_cero_iii'/'salida.ic03')).read_bytes())
assert h==__import__('hashlib').sha256(W.tobytes()).hexdigest()

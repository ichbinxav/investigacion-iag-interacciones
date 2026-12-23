from pathlib import Path
import numpy as np,sys,os,json
from modelo import Red
base=Path.cwd()
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
os.chdir(sys.argv[1])
from model import Model
m=Model(70,'safe')
red=Red(m)
W=np.vstack([w for _,w in m.stream('embed_out.weight')])
data={}
for f in ['fresh','audit']:
    ids=np.load(base/(f+'.npy'))
    count=delta=0;worst=0.
    for seq in ids:
        h=m.hidden(seq[None])
        v=np.stack([red.step(token,i) for i,token in enumerate(seq[:-1])])
        worst=max(worst,float(abs(h-v).max()))
        delta+=int(np.sum((h@W.T).argmax(1)!=(v@W.T).argmax(1)))
        count+=len(v)
    data[f]=dict(posiciones=count,discrepancias=delta,max_abs=worst)
    print(f,data[f],flush=True)
(base/'verificacion.json').write_text(json.dumps(data,indent=2)+'\n')

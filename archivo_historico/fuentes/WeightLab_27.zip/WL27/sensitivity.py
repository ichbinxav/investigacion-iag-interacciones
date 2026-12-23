import os
import sys
import json
from pathlib import Path
import numpy as np

work=Path.cwd()
qwen=work.parent/'WL26'/'qwen'
os.chdir(qwen)
sys.path.insert(0,str(qwen))
from evalmix import MLayer
ids=np.load('fair20.npz')['seq']
indices=np.r_[0:4,20:26]
teacher=np.load('inputs.npy').reshape(41,24,3584)[indices].reshape(-1,3584)
hold=teacher.copy()
def relative(reference, actual):
    return float(np.linalg.norm(actual-reference)/np.linalg.norm(reference))
rows=[]
for layer in range(28):
    mdl=MLayer(layer)
    joined,_,_=mdl.run(np.concatenate((teacher,hold)))
    isolated,hold=np.split(joined,2)
    reference=np.load(f'state{layer}.npy',mmap_mode='r')
    teacher=reference[0].copy()
    rows.append(dict(layer=layer,local_cal=relative(teacher[:96],isolated[:96]),local_test=relative(teacher[96:],isolated[96:]),
                     propagated=relative(teacher[96:],hold[96:]),scalar4_propagated=relative(teacher[96:],reference[1,96:])))
    print(rows[-1],flush=True)
    (work/'sensitivity.json').write_text(json.dumps(rows,indent=2))

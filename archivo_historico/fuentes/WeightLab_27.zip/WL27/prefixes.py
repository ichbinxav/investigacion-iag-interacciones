"""Audit each completed prefix against the BF16 states from WL26."""
import json
from pathlib import Path
import numpy as np
from compare import PARENT, calibration

results=[]
for layer in range(28):
    teacher=np.load(PARENT/'qwen'/f'state{layer}.npy',mmap_mode='r')[0]
    for family in ('BF16','GPTQ-Int4','AWQ'):
        path=Path(f'{family}-{layer:02d}.npz')
        if not path.exists():
            continue
        with np.load(path) as arrays:
            for name in arrays.files:
                x=arrays[name]
                if x.shape!=teacher.shape:
                    continue
                val={}
                for split,subset in [('cal',slice(None,calibration)),('hold',slice(calibration,None))]:
                    a,b=x[subset],teacher[subset]
                    val[split]=float(np.linalg.norm(a-b)/np.linalg.norm(b))
                    val[split+'_cosine']=float(np.sum(a*b)/(np.linalg.norm(a)*np.linalg.norm(b)))
                results.append(dict(layer=layer,method=name,**val))
Path('prefixes.json').write_text(json.dumps(results,indent=2))
for name in dict.fromkeys(row['method'] for row in results):
    subset=[row for row in results if row['method']==name]
    print(name,len(subset),round(subset[0]['hold'],6), round(subset[-1]['hold'],6))

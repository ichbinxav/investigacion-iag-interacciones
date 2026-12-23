from statistics8 import read,write
from pathlib import Path
import numpy as np
root=Path('larger/hold')
records={p.stem:read(p) for p in root.glob('first*json')}
rows=[['variant','reference','bpw','test_NMSE','control_NMSE','change_percent','low','high','bytes','SHA256']]
for k,v in sorted(records.items()):
 prev=root.parent/(k+'.json')
 if prev.exists():assert read(prev)['sha256']==v['sha256']
 for tag,u in sorted(records.items()):
    if tag==k:continue
    ix=np.random.default_rng(8149).integers(0,16,(30000,16))
    a,b=[np.array(o['SSE'])[16:] for o in (v,u)]
    assert np.allclose(v['signal'],u['signal'])
    boot=100*(a[ix].sum(1)/b[ix].sum(1)-1)
    rows.append([k,tag,v['bpw'],v['test'],u['test'],100*(v['test']/u['test']-1),*np.quantile(boot,[.025,.975]),v['bytes'],v['sha256']])
write('qwen_hold',rows)

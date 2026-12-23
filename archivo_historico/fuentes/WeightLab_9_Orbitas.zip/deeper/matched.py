"""Recompute the original BF16 hidden states, then encode only the byte-matched control."""
import run
import numpy as np
import json
from pathlib import Path
src=Path(__file__).parent
manifest=json.loads((src/'manifest.json').read_text())
ref=json.loads((src/'l1_global7_2.5.json').read_text())
assert ref['tag']=='global7'
if __name__=='__main__':
 ids=np.load(src/'ids.npy')[::2].copy()
 run.manifest.update(idsSHA=run.hashlib.sha256(ids).hexdigest(),selection='ids.npy[::2]',cal=256,test=256)
 x=run.embed(ids.ravel());run.info('embed')
 for l in range(2):
    run.do(l,x,ids,ref['bytes'])
    assert run.manifest['hidden_after_'+str(l)]==manifest['hidden_after_'+str(l)]
 assert run.manifest['ranges']==manifest['ranges']
 run.info('matched hidden states and BF16 hashes verified')

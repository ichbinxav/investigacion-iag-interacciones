import numpy as np
from pathlib import Path
f=Path('snap.log').read_text().splitlines()
a=np.array([list(map(int,l.split())) for l in f if l[0].isnumeric()]);assert a.shape==(15,4)
print(a.sum(axis=0),a[:,3].sum()/a[:,2].sum())

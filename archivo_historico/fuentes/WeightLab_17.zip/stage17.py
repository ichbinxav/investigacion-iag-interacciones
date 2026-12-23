from source16 import *
import numpy as np
ids=np.load('train.npy')
with cf.ThreadPoolExecutor(5) as pool:
 list(pool.map(fetch,[emb(int(j)) for j in np.unique(ids[:,:-1]//8192) if j>=13]))

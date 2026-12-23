from source16 import *
with cf.ThreadPoolExecutor(7) as pool:list(pool.map(fetch,[emb(j,True) for j in range(19)]))

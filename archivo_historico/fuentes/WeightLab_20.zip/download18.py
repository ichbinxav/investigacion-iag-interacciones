from source16 import *
with cf.ThreadPoolExecutor(7) as pool:list(pool.map(fetch,[*[emb(j) for j in range(3)],*[t for l in range(28) for t in spans(l)],*[emb(j,True) for j in range(19)]]))

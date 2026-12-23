from second import *
with cf.ThreadPoolExecutor(12) as pool:list(pool.map(fetch,[*[emb(j) for j in range(3,13)],*[emb(j,True) for j in range(19)],*[t for l in reversed(range(28)) for t in spans(l)]]))

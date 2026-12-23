from source import *
def get(l):
 while l>=4 and not os.path.exists(f'study15/l{l-4}.npz'):time.sleep(1)
 if not os.path.exists(f'study15/l{l}.npz'):
  for t in spans(l):fetch(t)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(get,range(28)))

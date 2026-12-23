from source16 import *
def download(t):
 if t[-1].startswith('L'):
  l=int(t[-1][1:].split('_')[0])
  if l>=2:
   while not os.path.exists(f'done{l-2}'):time.sleep(2)
  if os.path.exists(f'done{l}'):return
 fetch(t)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(8) as pool:list(pool.map(download,[*[emb(j) for j in range(3,13)],*[t for l in range(28) for t in spans(l)]]))

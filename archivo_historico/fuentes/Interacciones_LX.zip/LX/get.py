from source16 import *
tasks=[emb(j,True) for j in range(19)]+[list(spans(27))[-1]]
dig={x.split()[0]:x.split()[-1] for l in ['extra.log','download18.log'] for x in open(l) if len(x.split())==5}
def check(t):
 try:
    fetch(t)
    h=hashlib.file_digest(open(t[-1],'rb'),'sha256').hexdigest()
    print('match',t[-1],dig.get(t[-1])==h,flush=True)
 except Exception as e: print('failed',t[-1],type(e).__name__)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as pool:list(pool.map(check,[tasks[-1]]+[t for t in tasks[:-1] if t[-1] not in ['H0','H5','H12','H18']]))

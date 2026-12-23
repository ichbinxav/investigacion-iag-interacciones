"""Re-use or recompute the identical first 22 blocks for the targeted test."""
from evaluate import *
def prefix_file(split):return R/('first22_'+split+'.npy')
def prefix(split):
 p=prefix_file(split)
 if p.exists():return
 mask,_=choices()
 assert all(np.all(mask[k][13]==mask[k][15]) for l in range(22) for k in names(l))
 inputs=ids[6:,:-1] if split=='main' else np.load('extra.npy')[:8,:-1]
 x=input_rows(out,inputs)
 for l in range(22):
  t=time.monotonic()
  x=block(x,l,T,read_tiny(out,l),cfg,lambda k:loadstripe(k,mask[k][15]))
  print('prefix',split,l,round(time.monotonic()-t,2),flush=True)
 np.save(p,x)
def watch():
 while True:
  with np.load(R/'extra.npz') as z:
   l=int(z['l'])
   if l>21:return prefix('extra')
   if l==21:
    assert z['candidates'][-1]==15
    a=z['x'][-1].copy()
    assert a.shape==(N,D)
    np.save(prefix_file('extra'),a)
    print('captured',a.shape)
    return
  time.sleep(2)
if __name__=='__main__':
 if sys.argv[1:]==['watch']:watch()
 else:prefix('main')

from fast import *
for l in [0,1,2,3,27]:
 wait('done%d'%l)
 a=np.load('state%d.npy'%(l%2),mmap_mode='r')[16384:]
 np.save('hold%d.npy'%l,a)
 print(l,a.shape,flush=True)

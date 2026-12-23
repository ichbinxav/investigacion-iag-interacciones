from dictionary import *
for l in (0,3,13,27):
 wait('done'+str(l))
 f=np.load('feat%d.npy'%l).astype('f')[:L]
 y=Y[-1024:]
 for n in (1024,4096,15360):
  a=unit(f-f[:n].mean(0))
  vals=[];matches=[]
  for i in range(L-1024,L,64):
   sim=a[i:i+64]@a[:n].T
   idx=np.argpartition(-sim,64,axis=1)[:,:64]
   p=softmax(24*np.take_along_axis(sim,idx,1),axis=1)
   vals.extend((p*(Y[idx]==Y[i:i+64,None])).sum(1));matches.extend((Y[sim.argmax(1)]==Y[i:i+64]))
  print(l,n,round(float(np.mean(np.array(vals)>0)),4),round(float(np.mean(matches)),4),round(float(np.mean(vals)),4),flush=True)

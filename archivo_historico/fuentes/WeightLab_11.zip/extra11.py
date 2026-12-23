from lab11 import *
ids=np.delete(np.load('test7.npy'),np.arange(0,24,3),0)
out=[]
for ids0 in np.array_split(ids,2):
 t=s.embed(ids0)
 for i in range(24):t=apply(s.block(t,i),base[i]);print(i,flush=True)
 for z,y in zip(np.array_split(t,2),np.array_split(ids0,2)):
  out.append(evalset(y,z,{'control':zero,'iter':readcs('iter11.npz',4)}))
  json.dump(out,open('extra11.json','w'))

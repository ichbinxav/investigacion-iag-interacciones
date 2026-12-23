from traced import *
for name in ['cal','dev','test','extra']:
 ids=np.load(name+'.npy')
 for tag in ['v4c','safe']:
  m=Model(70,tag)
  for i,b in enumerate(np.array_split(ids[:8] if name=='cal' else ids,len(ids[:8] if name=='cal' else ids)//4)):
   if tag=='v4c':m.trace=[]
   h=m.hidden(b)
   if tag=='v4c':h=np.stack(m.trace[-4:],1)
   np.save(f'{tag}{name}{i}',h)
   print(tag,name,i,flush=True)

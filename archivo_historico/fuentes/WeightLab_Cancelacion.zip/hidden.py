from model import *
for tag in ['fp','v4c','safe','g4']:
 m=Model(70,tag)
 for name in (['cal'] if tag=='fp' else ['dev','new','ext']+(['cal','test','extra'] if tag=='v4c' else [])):
  ids=np.load(name+'.npy')
  x=[]
  for b in np.array_split(ids,len(ids)//(16 if name=='ext' else 4)):
   h=m.hidden(b)
   x.append(h.reshape(len(b),-1,512)[:,-1].copy() if name=='ext' else h)
  np.save(tag+name,np.vstack(x));print(tag,name,flush=True)

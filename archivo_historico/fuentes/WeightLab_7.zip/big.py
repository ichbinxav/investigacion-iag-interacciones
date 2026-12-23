from model import *
n=int(sys.argv[1])
ids=np.vstack([np.load('cal.npy')[:4],np.load('dev.npy')[:3],np.load('hold.npy')[::4][:8]])
def run(mode,kind):
 m=Model(n,mode);m.base=[]
 def adj(x,l):
  if kind=='teacher':
   m.base.append(x[:4].mean((0,1)));return x
  if kind=='dist':
   b=((means[l]-x[:4].mean((0,1)))*.5).astype('f2')
   m.base.append(b);return x+b.astype('f')
  return x
 m.adjust=adj
 h=m.hidden(ids if kind!='teacher' else ids[:4])
 np.save(str(n)+kind,h)
 print(kind,h.shape,flush=True)
 if m.base:np.save(str(n)+kind+'bias',m.base)
 return m.base
means=run('ref','teacher')
run('mix','plain')
run('mix','dist')

from path11 import *
from reader11 import read_tiny
def base_budget():
 return sum(base(k) for l in range(28) for k in names(l))+sum((out/f).stat().st_size for f in commonfiles() if not f.startswith('H'))
def scores_bf():
 x=np.load(R/'bf27.npy')[M:]
 w=read_tiny(out,27)['model.norm.weight'];x=norm(x,w,1e-6)
 y=ids[6:,1:].ravel()
 mx=np.full(N,-np.inf);den=np.zeros(N);hit=np.full(N,np.nan);pred=np.zeros(N,'i')
 for j in range(19):
  s=j*8192;h=bf(np.memmap(src/f'H{j}','<u2','r').reshape(-1,D))
  z=x@h.T
  sel=np.where((y>=s)&(y<s+len(h)))[0];hit[sel]=z[sel,y[sel]-s]
  cur=z.max(1);pred=np.where(cur>mx,z.argmax(1)+s,pred);new=np.maximum(mx,cur)
  z-=cur[:,None];np.exp(z,out=z)
  den=den*np.exp(mx-new)+z.sum(1,dtype='d')*np.exp(cur-new);mx=new
  del z,h
 assert np.isfinite(hit).all()
 np.savez('bf16.npz',labels=y,pred=pred,loss=mx-hit+np.log(den),acc=pred==y)
def build():
 wait(src/'done27');fmtfile()
 for j in range(19):vocab(j,True)
 wait(src/'ready28')
 b=base_budget();size=sum((out/f'H{j}.e8').stat().st_size for j in range(19))
 print('common base plus low body',b+size,targets[0],flush=True)
 if b+size>targets[0]:
  adj=((b+size-targets[0])*8)/(D*V)+.055
  assert adj<.45
  for j in range(19):
   u=bf(np.memmap(src/f'H{j}','<u2','r').reshape(-1,D))
   put(out/f'H{j}.e8',e8.matrix(u,None,int(u.size*(v_rate(j,True)-adj)/8),center=True)[0])
   del u
  print('rate adjustment all head stripes',adj,flush=True)
 print(choices()[1],flush=True)
 (R/'headready').touch()
 scores_bf()
 index()
 (R/'indexed').touch()
if __name__=='__main__':build()

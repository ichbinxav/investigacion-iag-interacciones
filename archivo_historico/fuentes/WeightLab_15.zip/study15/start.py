from body import *
def old(i):return np.load(f'study14/l{i}.npz')['x'][:2]
def oldids():return np.stack(sample('cal7',2)+sample('test7',8))
if __name__=='__main__':
 w=read('model.norm.weight').astype('f')
 a,b=old(27)
 z=np.load('study13/multi.npz')
 X=np.hstack([unit(old(i)[1]) for i in z['layers']])
 delta=((X/np.sqrt(X.shape[1]))@z['A'].astype('f').T)@z['Z'].astype('f')
 F=unit(a)*w;V=fp(F[:M]);L=unit(unit(b)+delta)*w
 arr=np.empty((len(F)+M+len(L),152064),'f')
 for j in range(19):
  h=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)
  for i in range(0,len(h),2048):
   o=j*8192+i;W=h[i:i+2048].astype('f')
   arr[:,o:o+len(W)]=np.vstack([F@W.T,np.vstack([V,L])@quant(W).T])
  print(j,flush=True)
 np.save('study15/oldlogits.npy',arr);np.save('study15/V.npy',V.astype('f2'))

from frozen import *
m=Frozen()
params=np.fromfile('groups.fix','<f2').astype('f').reshape(-1,2).repeat(128,0)
def evalset(name,variants):
 X=np.load(name+'States.npy');y=m.mapping[np.load(name+'.npy')[:,1:].ravel()]
 W=np.vstack([w for i,w in m.stream(K)])
 C=[]
 for tag,z in variants.items():
  F=np.zeros((50304,2),'f');F[:48000]=z.astype('f')/np.array([384.,64.])
  C.append(F)
 loss=[];acc=[]
 for j in range(0,len(X),256):
  z=(X[j:j+256]@W.T)*(1+params[:,0])+params[:,1]
  v=y[j:j+256];ii=np.arange(len(v));z-=logsumexp(z,1,keepdims=True)
  d=[];h=[]
  for t in C:
   u=z+((z+9)*t[:,0]+t[:,1])
   d.append(logsumexp(u,1)-u[ii,v]);h.append(u.argmax(1)==v)
  loss.append(np.array(d));acc.append(np.array(h))
 L=np.concatenate(loss,1).astype(float);A=np.concatenate(acc,1);np.save(name+'final',np.stack([L,A]))
 for c,r,h in zip(variants,L,A):print(name,c,np.exp(r.mean()),h.mean(),flush=True)
 return list(variants)[np.argmin(L.mean(1))]
if __name__=='__main__':
 assert open('more.log').read().strip().endswith('part 7')
 variants={'original':np.fromfile('root.fix','i1').reshape(-1,2)}
 for k,(t,z,e,zz,ze) in enumerate(np.load('stats7.npy')):
  for lam in (.08,.4):
   u=((ze-z*e/t)/(zz-z*z/t+lam*t)).clip(-.3,.3)
   a=(e-z*u)/t
   variants[f'{k}-{lam}']=np.rint(np.stack([u*384,a*64],1)[:48000]).clip(-127,127).astype('i1')
 winner=evalset('dev',variants)
 print('locked',winner,flush=True)
 variants[winner].tofile('tokens.fix')
 for tag in ['fresh','hold']:evalset(tag,{winner:variants[winner]})

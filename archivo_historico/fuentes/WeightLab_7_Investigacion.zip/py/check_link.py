"""Recompute the selected mass and linear term from the finite model. Original 70M required."""
from joint7 import *
m=Patched(70,'pkg25').apply('70_pkg25_jointmenu')
src=Model(70,'fp');C=np.load('cal.npy');X=src.hidden(C);Y=m.hidden(C)
W=np.vstack([w for _,w in src.stream('embed_out.weight')])[np.argsort(m.mapping)];W-=W.mean(0)
den=np.full(len(X),-np.inf)
for i in range(0,len(W),1024):den=np.logaddexp(den,logsumexp((X@W[i:i+1024].T).astype('d'),axis=1))
D=np.load('mass_pkg25_joint.npz');a=np.load('witness7.npz')['a']
errors=[];count=0
for j,(i,V) in enumerate(m.stream('embed_out.weight')):
 z=X@W[i:i+len(V)].T;p=np.exp(z-den[:,None])
 out=(Y@V.T).astype('d')
 Z=np.exp(out-den[:,None]).sum(1);H=(p*(out-z)).sum(1)
 errors.append([abs(Z-D['Z'][j,a[j]]).max(),abs(H-D['H'][j,a[j]]).max()]);count+=1
print(count,'blocks, max absolute Z,H differences',np.max(errors,0),flush=True)
assert count==50 and max(np.max(errors,0))<1e-4
assert digest(m)==json.load(open('portable7.json'))['70_pkg25_jointmenu']['sha256_weights']

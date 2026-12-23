from frozen import *
m=Frozen();s=Model(70,'safe')
# align columns and obtain model logits on 512 calibration positions
ids=np.load('cal.npy')[:4]
A=m.hidden(ids);R=s.hidden(ids)
def lgt(m,x):
 return np.hstack([x@w.T for i,w in m.stream(K)])
z=lgt(m,A);p=softmax(lgt(s,R),1)[:,np.argsort(m.mapping)]
q=softmax(z,1)
def block(t):return t.reshape(512,-1,128).sum(2)
# fully coupled 2D-per-group Fisher via diag blocks minus low rank
q0=block(q);q1=block(q*z);q2=block(q*z*z)
g=np.r_[q1.sum(0)-block(p*z).sum(0),q0.sum(0)-block(p).sum(0)].astype(float)
U=np.c_[q1,q0].astype(float)
F=np.block([[np.diag(q2.sum(0)),np.diag(q1.sum(0))],[np.diag(q1.sum(0)),np.diag(q0.sum(0))]])-U.T@U
r=len(g)//2
F+=np.diag(np.r_[q0.sum(0)*.25+.3,q0.sum(0)*.04+.04])
v=-np.linalg.solve(F,g)
u,h=np.split(v,2)
u=u.clip(-.15,.15);h=h.clip(-1,1)
# choose adjacent quantization levels for each pair jointly with exact softmax denominator
den=logsumexp(z,axis=1);mass=np.ones(len(z),float)
out=np.zeros((r,2),'f')
gain=0.;trace=[]
for i in np.argsort(-q0.sum(0)):
 sl=slice(128*i,128*(i+1));x=z[:,sl];P=p[:,sl];Q=q[:,sl]
 L=[0,*np.unique(np.array([np.floor(u[i]*64),np.ceil(u[i]*64)])/64)]
 H=[0,*np.unique(np.array([np.floor(h[i]*8),np.ceil(h[i]*8)])/8)]
 best=(0.,0.,0.,np.zeros(len(z)))
 for a in L:
  for b in H:
   delta=x*np.float32(a)+np.float32(b)
   inc=(Q*np.expm1(delta)).sum(1)
   change=(np.log1p(inc/mass)-(P*delta).sum(1)).mean()
   if change<best[0]:best=(change,a,b,inc)
 cost,a,b,inc=best;mass+=inc;gain+=cost;out[i]=a,b;trace.append(gain)
out.astype('<f2').tofile('groups.fix')
print('gain',gain,'changed',(out!=0).any(1).sum(),flush=True)
d=z*np.repeat(out[:,0],128)+np.repeat(out[:,1],128)
print('direct',np.mean(logsumexp(z+d,1)-den-(p*d).sum(1)),flush=True)

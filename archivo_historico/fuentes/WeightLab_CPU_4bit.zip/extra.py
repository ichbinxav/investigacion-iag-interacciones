del bufs,buf,out,methods
def err(v):return 100*np.sqrt(sum(np.sum((x@v[i:i+128].T-ref[:,i:i+128])**2) for i in range(0,2048,128)))/norm
# Exact pair reuse within columns, nonoverlapping blocks of two
codes=np.concatenate([q&15,q>>4],1).reshape(2048,256,2)
pairs=codes[:,:,0].astype(np.uint16)*16+codes[:,:,1]
pairs+=256*np.repeat(np.concatenate(C).reshape(2048,4).astype(np.uint16),64,axis=1)
count=sum(len(np.unique(t)) for t in pairs.T)
del pairs
# Kronecker rank 16: 16*(64*32+32*16) float32
R=W.reshape(64,32,32,16).transpose(0,2,1,3).reshape(2048,512)
_,U=np.linalg.eigh(R.T@R);U=U[:,-16:]
K=((R@U)@U.T).reshape(64,32,32,16).transpose(0,2,1,3).reshape(W.shape)
ke=err(K);del K,R,U
# two-stage shared 8-level base + one refinement bit
B=book.reshape(2,8,2).mean(2)
base=B[np.concatenate(C)[:,None],codes.reshape(-1,128)//2]*s[:8192,None]
base=base.reshape(w.shape)
# normal prior centered on original scales, Gaussian likelihood
def fit(M):
 return np.vstack([fitblock(M[i:i+128],W[i:i+128]) for i in range(0,len(W),128)])
def fitblock(M,W):
 Z=np.array([cal[:,k:k+128]@M[:,k:k+128].T for k in range(0,512,128)]).transpose(2,1,0).copy()
 Y=(cal@W.T).T
 G=Z.transpose(0,2,1)@Z
 reg=np.trace(G,axis1=1,axis2=2)[:,None,None]*.01
 H=G+reg*np.eye(4)
 u=np.linalg.solve(H,Z.transpose(0,2,1)@(Y-Z.sum(2))[:,:,None])[:,:,0]
 return (M.reshape(-1,4,128)*(1+u.astype('f'))[:,:,None]).reshape(M.shape)
hi=fit(w);lo=fit(base)
def mix(ix):
 m=lo.copy();m[ix]=hi[ix];return err(m)
def best(z):return np.argsort(z)[-1024:]
score=lambda z:np.concatenate([((cal@(z[i:i+128]-W[i:i+128]).T)**2).sum(0) for i in range(0,2048,128)])
sel=best(score(lo)-score(hi))
print(layer,'extra',count,err(w),ke,err(base),err(hi),err(lo),mix(sel),mix(best(((lo-W)**2-(hi-W)**2).sum(1))),mix(rng.permutation(2048)[:1024]),flush=True)
# recover fitted relative multipliers from dequantized blocks
adj=s.copy()
adj[:8192]*=hi[:,::128].ravel()/w[:,::128].ravel()
assert np.isfinite(adj).all()
qp=(codes[:,:,0]*16+codes[:,:,1]).copy()
pair=ct.CDLL('./pair.so').pair;pair.argtypes=[P]*5;pair.restype=None
ww=np.empty(W.size,np.uint8);gg(1,p(ww),p(W),None)
x2=np.load(f'alice{layer}.npy');r2=x2@W.T
a1=[(p(q),p(adj),p(book),p(v),p(y),1) for v in x2]
a2=[(p(qp),p(adj),p(book),p(v),p(y)) for v in x2]
a3=[(1,p(ww),p(v),p(y)) for v in x2]
a4=[(p(q),p(s),p(book),p(v),p(y),1) for v in x2]
F=[lambda i:fn(*a1[i]),lambda i:pair(*a2[i]),lambda i:gg(*a3[i]),lambda i:fn(*a4[i])]
out=np.empty_like(r2);E=[]
for m,h in enumerate(F):
 for j in range(len(x2)):h(j);out[j]=y
 if m<2:assert np.linalg.norm(out-x2@hi.T)/np.linalg.norm(out)<1e-5
 E.append(np.linalg.norm(out-r2)*100/np.linalg.norm(r2))
T=[[] for _ in F]
for rep in range(13):
 for m in rng.permutation(4):
  h=F[m];t=time.perf_counter_ns()
  for j in range(32):h(j)
  T[m].append((time.perf_counter_ns()-t)/32000)
for i,nm in enumerate(['MAP','pairs','K','orig']):print(layer,nm,E[i],np.median(T[i]),*T[i],flush=True)

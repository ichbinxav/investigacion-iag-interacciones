from model import *
from pack import unpack
V=50304;K='embed_out.weight'
def original():
 fp=Model(70,'fp')
 return np.memmap(fp.path,offset=fp.idx[K][0][2],dtype='<f2',mode='r',shape=(V,512))
def blocks(m):
 for i,sh,o,n in m.idx[K]:
  m.file.seek(o);b=m.file.read(n);assert b[:1]==b'P'
  u,b=unframe(b[1:]);a,b=unframe(b)
  yield i,np.frombuffer(u,'<f4'),np.frombuffer(a,'<f4').view('<u4').__and__(np.uint32(4294967040)).view('<f4'),b,sh
def restored(u,a,b,sh):
 W=unpack(sh,b)
 return W+(a.astype('f')-W@u)[:,None]*u
def train():
 m=Model(70,'c124');R=original();order=np.argsort(m.mapping)
 X=np.load('Y1.24.npy').astype(float);Y=np.load('fpcal.npy').astype(float)
 # centered logit ridge regression with rank constraint
 B=X.copy();B[:,0]+=0
 C=B.T@B;D=B.T@Y
 L=np.linalg.cholesky(C+np.eye(512)*np.trace(C)/512*.12)
 J=np.linalg.solve(L,C);H=np.linalg.solve(L,D)
 mats=[np.memmap(f'tmp{i}',mode='w+',dtype='f',shape=(V,512)) for i in range(3)]
 for i,u,a,b,sh in blocks(m):
  r=slice(i,i+len(a));W=restored(u,a,b,sh);A=R[order[r]].astype('f')
  mats[0][r]=(A-W)@J.T
  mats[1][r]=A@H.T-W@J.T
  mats[2][r]=A@(H-J).T
 for name,M in zip(['head','joint','upstream'],mats):
  mean=M.mean(0,dtype=float);G=np.zeros_like(C)
  for i in range(0,V,1024):
   Z=M[i:i+1024]-mean;G+=Z.T@Z
  e,U=np.linalg.eigh(G);U=U[:,-2:];P=np.linalg.solve(L.T,U)
  A=np.vstack([(M[i:i+1024]-mean)@U for i in range(0,V,1024)])
  # symmetric 8 bit factors per 1024 rows
  P=P.astype('f2');z=[];sc=[]
  for i in range(0,V,1024):
   v=A[i:i+1024];s=(abs(v).max(0)/127).astype('f2');q=np.rint(v/s).clip(-127,127).astype('i1')
   sc.append(s);z.append(q)
  np.savez(name,P=P,S=np.stack(sc),Q=np.vstack(z))
  print(name,e[-2:].sum()/e.sum(),flush=True)
 for i in range(3):os.remove(f'tmp{i}')
if __name__=='__main__':train()

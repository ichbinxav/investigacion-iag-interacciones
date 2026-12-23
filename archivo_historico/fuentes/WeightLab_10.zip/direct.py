from globalfit import *
from qcore import Qwen
import rans,codec
s=Qwen();cs=readcs('q_trust.npz',s.L)
def key(i):return f'model.layers.{i}.mlp.down_proj.weight'
def raw(i):
 off,n,(m,d)=s.m.parts[key(i)];f=s.m.fp;f.seek(off);b=f.read(n);h=4+2*((1+b[0])*d+m)
 return b[:h],rans.decode(b[h:]).reshape(m,d)
def hook(g,c):
 u,v,sig=c[-3:];a=(u*sig*v).reshape(-1,u.shape[-1]);h,z=raw(idx);m,d=z.shape
 scale=np.frombuffer(h,'<f2',offset=4).astype('f')
 rows=scale[-m:];cols=scale[:d]
 cand=[]
 for j in range(0,m,128):
  G=g.reshape(-1,m)[:,j:j+128].T@a
  G*=rows[j:j+128,None];G/=cols
  Z=z[j:j+128]
  for k in (0,2,4):
   diff=Z[:,k::8]-Z[:,k+1::8]
   score=(G[:,k::8]-G[:,k+1::8])*diff
   score[abs(diff)!=1]=0
   ii=np.argpartition(score.ravel(),-256)[-256:]
   cand.extend(zip(score.ravel()[ii],j*d+8*ii+k))
 inds=np.array([i for val,i in sorted(cand,reverse=True)[:1024] if val>0],dtype='i')
 np.save('swap%d.npy'%idx,inds);print(idx,len(inds),flush=True)
 del G,Z,z,a,cand
 return Qwen.backward(s,g,c)
if __name__=='__main__':
 s.backward=hook
 for idx,x,dx in back(s,np.load('cal7.npy')[:4,:65],cor=cs):pass

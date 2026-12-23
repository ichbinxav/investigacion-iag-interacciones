from fast import *
from rates16 import rate
from scipy.special import logsumexp
# 0 BF16, 1 local Q4, 2 protected, 3..7 incremental
seq=np.vstack([ids,np.load('test7.npy')[:,-25:]])
R=len(seq)*24
targets=seq[:,1:].ravel()
def embed(idx):
 out=np.empty((len(idx),D),'f')
 for j in np.unique(idx//8192):
  p='E'+str(j);wait(p);t=np.memmap(p,'<u2','r').reshape(-1,D)
  mask=idx//8192==j;out[mask]=bf(t[idx[mask]%8192])
 return out
def half(v):return v.astype('f2').astype('f')
def rms(x):return np.sqrt((x*x).mean(0)+1e-12)
def rot(x,theta):
 a,b=x[...,::2],x[...,1::2]
 c,s=np.cos(theta),np.sin(theta)
 y=np.empty_like(x);y[...,::2]=c*a+s*b;y[...,1::2]=c*b-s*a
 return y
def lin18(k,x,l):
 d,n=info[k+'.weight'][3];y=np.empty((8,R,d),'f')
 b=4 if l<4 else 3 if 'v_proj' in k or ('o_proj' in k and l<16) else 2
 down='down_proj' in k
 # joint scaling of up rows and inverse down columns
 if down:
  joint=half(np.clip((rms(x[4,:M])/np.mean(rms(x[4,:M])))**.38,.25,4))
  aux[k+'joint']=joint.astype('f2')
 # next-token covariance in a 16-dimensional sketch
 u=x[0,:M];u=u-u.mean(0);s=rms(u)
 sal=rms(sketch.T@(u/s))
 scale=half(np.clip((s/s.mean())**.42*(sal/sal.mean())**.35,.35,4))
 aux[k+'sal']=scale.astype('f2')
 a,c=(u/scale)[:,::2],(u/scale)[:,1::2]
 theta=half(.5*np.arctan2(np.mean(2*a*c,0),np.mean(a*a-c*c,0))+np.pi/4)
 aux[k+'rot']=theta.astype('f2')
 X=rot(x[6:]/scale,theta).reshape(-1,n)
 for i in range(0,d,2048):
  end=min(i+2048,d);w=raw(k+'.weight',l,i,end)
  z=y[:,:,i:end]
  z[0]=mm(x[0],w)
  q4=quant(w,4)
  low=q4 if b==4 else quant(w,b)
  z[1]=mm(x[1],q4)
  z[2:4]=mm(x[2:4].reshape(-1,n),low).reshape(2,R,-1)
  if down:z[4]=mm(x[4]/joint,quant(w*joint,b))
  else:z[4]=mm(x[4],low)
  sc=scale*joint if down else scale
  z[5]=mm(x[5]/sc,quant(w*sc,b))
  z[6:]=mm(X,quant(rot(w*scale,theta),b)).reshape(2,R,-1)
 if k+'.bias' in info:y+=raw(k+'.bias',l)
 return y
def run(x,l):
 k=f'model.layers.{l}.';a=norm(x,raw(k+'input_layernorm.weight',l),1e-6)
 q,h,v=[lin18(k+'self_attn.'+p+'_proj',a,l) for p in 'qkv']
 y=attention(q,h,v,cfg,len(seq)*8,24).reshape(8,R,D)
 x=x+lin18(k+'self_attn.o_proj',y,l)
 a=norm(x,raw(k+'post_attention_layernorm.weight',l),1e-6)
 u=lin18(k+'mlp.gate_proj',a,l);u*=expit(u);u*=lin18(k+'mlp.up_proj',a,l)
 x+=lin18(k+'mlp.down_proj',u,l)
 for j in range(3,8):
  r=x[j,:M];err=x[0,:M]-r
  g=half(np.clip((r*err).sum(0)/((r*r).sum(0)+M*rms(r).mean()**2+1e-9),-.25,.25))
  bias=half(.35*(err-r*g).mean(0))
  x[j]+=x[j]*g+bias
  aux['g'+str(j)]=np.stack([g,bias]).astype('f2')
 # shared projection across all layers, ridge residual decoder
 f=norm(x[7],1,1e-6)@basis
 A=f[:M];G=A.T@A
 W=half(np.linalg.solve(G+np.eye(32,dtype='f')*np.trace(G)/16,A.T@(x[0,:M]-x[7,:M])))
 aux['decoder']=W.astype('f2');x[7]+=f@W
 return x
if __name__=='__main__':
 rng=np.random.default_rng(18)
 basis=half(rng.standard_normal((D,32),dtype='f')/np.sqrt(np.float32(D)))
 np.save('basis18.npy',basis.astype('f2'))
 sketch=norm(embed(targets[:M]),1,1e-6)@basis[:,:16]
 start=max([i for i in range(28) if os.path.exists(f'ck{i}.npy')]+[-1])
 if start<0:
  a=embed(seq[:,:-1].ravel());x=np.stack([a,quant(a,4)]+[quant(a,2)]*6)
 else:x=np.load(f'ck{start}.npy')
 for l in range(start+1,28):
  for *_,p in spans(l):wait(p)
  aux={};t=time.time();x=run(x,l);assert np.isfinite(x).all()
  np.savez(f'aux{l}.npz',**aux)
  np.save('temp.npy',x);os.replace('temp.npy',f'ck{l}.npy')
  if l:os.remove(f'ck{l-1}.npy')
  r=norm(x[:,264:408],1,1e-9)
  print(l,round(time.time()-t,1),np.round((r*r[0]).mean((1,2)),4),flush=True)

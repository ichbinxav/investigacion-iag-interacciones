from head20 import *
def lin4(k,x,l,st):
 d,n=info[k+'.weight'][3];y=np.empty((R,d),'f')
 label='down' if 'down_proj' in k else 'mlp' if 'mlp' in k else 'o' if 'o_proj' in k else 'qkv'
 sc=scale(st[label])
 for i in range(0,d,2048):
  end=min(i+2048,d);w=raw(k+'.weight',l,i,end)
  y[:,i:end]=mm(x,tc20(w*sc,4)/sc)
 if k+'.bias' in info:y+=raw(k+'.bias',l)
 return y
def block4(x,l):
 st=np.load(f'stat20_{l}.npz');k=f'model.layers.{l}.';a=norm(x,raw(k+'input_layernorm.weight',l),1e-6)
 q,h,v=[lin4(k+'self_attn.'+p+'_proj',a,l,st) for p in 'qkv']
 y=attention(q,h,v,cfg,len(seq),24).reshape(R,D)
 x=x+lin4(k+'self_attn.o_proj',y,l,st)
 a=norm(x,raw(k+'post_attention_layernorm.weight',l),1e-6)
 u=lin4(k+'mlp.gate_proj',a,l,st);u*=expit(u);u*=lin4(k+'mlp.up_proj',a,l,st)
 return x+lin4(k+'mlp.down_proj',u,l,st)
if __name__=='__main__':
 start=max([i for i in range(28) if Path(f'fair20_{i}.npy').exists()]+[-1])
 x=tc20(embed(seq[:,:-1].ravel()),4) if start<0 else np.load(f'fair20_{start}.npy')
 for l in range(start+1,28):
  t=time.time();x=block4(x,l);assert np.isfinite(x).all()
  np.save('tmp4.npy',x);os.replace('tmp4.npy',f'fair20_{l}.npy')
  if l:os.remove(f'fair20_{l-1}.npy')
  print(l,round(time.time()-t,1),flush=True)
 x=norm(x,raw('model.norm.weight',27),1e-6)
 ss=np.load('heads20.npz')['full']
 base=norm(np.load('teacher20.npy'),raw('model.norm.weight',27),1e-6)
 Z=np.empty((2,M,152064),'f')
 for i,w in chunks():
  Z[0,:,i:i+len(w)]=mm(base[:M],w)
  Z[1,:,i:i+len(w)]=mm(x[:M],candidate(w,ss))
 teacherP=stats(Z[0]);old=stats(Z[1]);before=kl(teacherP,old)
 P=len(targets)-M;tgt=targets[M:]
 F=np.array([.4,.55,.7,.85,1.,1.15,1.3],dtype='f')
 den=np.full((2,len(F),P),-np.inf);true=np.full((2,P),np.nan)
 mx=np.full((2,P),-np.inf);pred=mx.copy()
 choice=np.zeros(152064,'u1');bound=0
 for start,w in chunks():
  sl=slice(start,start+len(w));b=tc20(w,4);q=candidate(w,ss)
  best=q.copy();cost=np.zeros(len(w));p=np.exp(teacherP[:,sl]);r=np.exp(old[:,sl])
  for code,alpha in enumerate([.91,1.10],1):
   alt=candidate(w,ss,alpha);diff=mm(x[:M],alt)-Z[1,:,sl]
   score=(r*np.expm1(diff)-p*diff).sum(0)
   take=score<cost;cost[take]=score[take];best[take]=alt[take];choice[sl][take]=code
  bound+=cost.sum()/M
  Z[1,:,sl]=mm(x[:M],best)
  z=np.stack([mm(x[M:],q),mm(x[M:],best)])
  mask=(tgt>=start)&(tgt<start+len(w));true[:,mask]=z[:,mask,tgt[mask]-start]
  m=z.max(2);pred=np.where(m>mx,z.argmax(2)+start,pred);mx=np.maximum(mx,m)
  for j,f in enumerate(F):den[:,j]=np.logaddexp(den[:,j],logsumexp(z*f,2))
  if start%8192==0:print(start,flush=True)
 loss=den-true[:,None,:]*F[None,:,None]
 after=kl(teacherP,stats(Z[1]))
 print('KL before/after/difference/bound',before,after,after-before,bound,np.bincount(choice),flush=True)
 assert np.isfinite(loss).all() and after-before<=bound+1e-4
 np.savez('fair20.npz',loss=loss,pred=pred,factor=F,seq=seq,choice=choice,before=before,after=after,bound=bound)

from code19 import *
# BF16, TC4, fixed, adaptive, two survivors, shared, cancellation
basis=half(np.random.default_rng(991).standard_normal((D,32),dtype='f')/np.sqrt(np.float32(D)))
def lin(k,x,l,aux):
 d,n=info[k+'.weight'][3];y=np.empty((8,R,d),'f')
 for i in range(0,d,2048):
  end=min(i+2048,d);w=raw(k+'.weight',l,i,end)
  z=y[:,:,i:end];z[0]=mm(x[0],w)
  high,_=tc(w,4);z[1]=mm(x[1],high)
  if l<4 or 'attn' in k:
   z[2:]=mm(x[2:].reshape(-1,n),high).reshape(6,R,-1)
  else:
   low,_=tc(w,3)
   if 'down_proj' in k:
    # protect 1/16 of rows by calibration error reduction
    m=(end-i)//16
    f=mm(x[0,:M],w-low);g=mm(x[0,:M],w-high)
    idx=np.argsort(np.mean(f*f-g*g,0))[-m:]
    aux['rows'+str(i)]=idx.astype('u2')
    fixed=low.copy();fixed[:m]=high[:m];z[2]=mm(x[2],fixed)
    low[idx]=high[idx]
    z[3:]=mm(x[3:].reshape(-1,n),low).reshape(5,R,-1)
   else:z[2:]=mm(x[2:].reshape(-1,n),low).reshape(6,R,-1)
 if k+'.bias' in info:y+=raw(k+'.bias',l)
 return y
def block(x,l,cost,aux):
 orig=x;k=f'model.layers.{l}.';a=norm(x,raw(k+'input_layernorm.weight',l),1e-6)
 q,h,v=[lin(k+'self_attn.'+p+'_proj',a,l,aux) for p in 'qkv']
 y=attention(q,h,v,cfg,len(seq)*8,24).reshape(8,R,D)
 x=x+lin(k+'self_attn.o_proj',y,l,aux)
 a=norm(x,raw(k+'post_attention_layernorm.weight',l),1e-6)
 u=lin(k+'mlp.gate_proj',a,l,aux);u*=expit(u);u*=lin(k+'mlp.up_proj',a,l,aux)
 x+=lin(k+'mlp.down_proj',u,l,aux)
 del u,a,q,h,v,y
 # two-state gain trellis over residual branches
 prev=x[4:6].copy();new=[];teacher=norm(x[0,:M],1,1e-6)
 for j,r in enumerate([.94,1.06]):
  cand=orig[4:6]+r*(prev-orig[4:6])
  score=cost+np.mean((norm(cand[:,:M],1,1e-6)-teacher)**2,(1,2))
  p=int(score.argmin());new.append(score[p]);x[j+4]=cand[p];aux['parent'+str(j)]=p
 # common low rank basis
 f=norm(x[6],1,1e-6)@basis;A=f[:M];G=A.T@A
 W=half(np.linalg.solve(G+np.eye(32,dtype='f')*np.trace(G)/8,A.T@(x[0,:M]-x[6,:M])))
 aux['decoder']=W.astype('f2');x[6]+=f@W
 # anticorrelate block update with accumulated error
 update=x[7]-orig[7];err=x[7,:M]-x[0,:M];U=update[:M]
 g=half(np.clip(-(U*err).sum(0)/((U*U).sum(0)+np.mean(U*U)*M+.00001),-.2,.2))
 aux['cancel']=g.astype('f2');x[7]+=update*g
 return x,np.array(new)
if __name__=='__main__':
 start=max([i for i in range(28) if os.path.exists(f'state19_{i}.npz')]+[-1])
 if start<0:
  a=embed(seq[:,:-1].ravel());x=np.stack([a]+[tc(a,4)[0]]*7);cost=np.zeros(2)
 else:
  z=np.load(f'state19_{start}.npz');x=z['x'];cost=z['cost']
 for l in range(start+1,28):
  t=time.time();aux={};x,cost=block(x,l,cost,aux);assert np.isfinite(x).all()
  np.savez(f'learn19_{l}.npz',**aux)
  np.savez('next19.npz',x=x,cost=cost);os.replace('next19.npz',f'state19_{l}.npz')
  if l:os.remove(f'state19_{l-1}.npz')
  r=norm(x[:,M:M+48],1,1e-6)
  print(l,round(time.time()-t,1),np.round((r*r[0]).mean((1,2)),3),cost,flush=True)

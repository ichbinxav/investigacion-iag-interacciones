import gptq
from fetch11 import h
from qcore import np,att,rms
from codec import matrix,recover,bf
import json
E=np.memmap('emb11.raw','<u2','r').reshape(-1,3584)
ids=np.load('test7.npy');ids=np.stack([r[r<8192][:48] for r in ids if sum(r<8192)>=48])
ids=ids[8:];B,T=ids.shape;print(B,T,flush=True)
cs=np.arange(T,dtype='f')[:,None]*1e6**(-np.arange(0,128,2,dtype='f')/128)
results={}
for i in [0,1]:
 k=f'model.layers.{i}.self_attn.'
 raw=np.memmap(f'a{i}.raw','<u2','r')
 def get(n):
  t=h[k+n];a,b=t['data_offsets'];c=h[k+'k_proj.bias']['data_offsets'][0]
  return bf(raw[(a-c)//2:(b-c)//2]).reshape(t['shape'])
 x=rms(bf(E[ids]),bf(np.fromfile(f'n{i}.raw','<u2')),1e-6)[0]
 def run(mode):
  size=0;num=0
  def w(n):
   nonlocal size,num
   a=get(n+'_proj.weight');num+=a.size
   if mode=='bf':return a
   if mode=='GPTQmix':
    train=(x if n!='o' else aout)[:8].reshape(-1,3584)
    H=train.T@train
    R=gptq.factor(H)
    bits=4 if n in 'kv' else 2;size+=a.size*bits//8+20*(a.size//128)//8
    for j in range(0,len(a),256):
     sl=slice(j,j+256)
     a[sl]=gptq.dequant(*gptq.quant(a[sl],H,bits=bits,R=R))
    return a
   rate=({'k':3.88,'v':3.88,'q':2.28,'o':2.28}[n] if mode=='mix' else float(mode))
   # chunk rows, including all scales
   out=[]
   for b in np.array_split(a,max(1,len(a)//256)):
    z,_=matrix(b,None,int(rate*b.size/8)-16)
    size+=len(z)+16;out.append(recover(z,b.shape))
   return np.vstack(out)
  def proj(n):
   return (x@w(n).T+get(n+'_proj.bias')).reshape(B,T,-1,128).transpose(0,2,1,3)
  a,_=att(proj('q'),proj('k'),proj('v'),np.cos(cs),np.sin(cs),28,4)
  aout=a.transpose(0,2,1,3).reshape(B,T,-1)
  y=aout@w('o').T
  return y[8:],size*8/num
 truth,_=run('bf')
 for mode in ['GPTQmix']:
  y,r=run(mode);err=float(np.linalg.norm(y-truth)/np.linalg.norm(truth))
  results[str(i)+mode]=[r,err];print(i,mode,r,err,flush=True)
  json.dump(results,open('mixed7.json','w'))

"""Interacciones XLVI. Each target band is queried only by a block mean operator."""
import torch as T, torch.nn as nn, torch.nn.functional as F, numpy as np,pyarrow.parquet as pq,sys,time,resource,hashlib
T.set_num_threads(3);T.manual_seed(460);np.random.seed(460)
def load(file):
 for a in pq.ParquetFile(file).iter_batches(batch_size=64):
    x=T.from_numpy(a.column(0).values.values.values.to_numpy().copy().reshape(-1,13,64,64).astype('float32'))
    yield x[:,1:4],x[:,[0,4,5,6,7,8,9,10,11,12]],a.column(2).to_pylist(),a.column(1).to_pylist()
def project(g,k):
 if k==256:return g
 # Average disjoint pairs, with different axes across spectral bands.
 return T.cat([F.avg_pool2d(g[:,::2],(1,2)).repeat_interleave(2,dim=3),F.avg_pool2d(g[:,1::2],(2,1)).repeat_interleave(2,dim=2)],1)[:,[0,5,1,6,2,7,3,8,4,9]]
def measure(y,k):return project(F.avg_pool2d(y,4),k)
def up(x):return F.interpolate(x,scale_factor=4,mode='nearest')
def center(u):
 m=u.mean((2,3),keepdim=True);s=u.std((2,3),keepdim=True).clamp(min=8)
 return (u-m)/s,m,s
class Model(nn.Module):
 def __init__(self,k):
    super().__init__();self.k=k
    self.net=nn.Sequential(nn.Conv2d(58,64,1),nn.GELU(),*[j for _ in range(4) for j in (nn.Conv2d(64,64,3,padding=1,padding_mode='replicate'),nn.GELU())],nn.Conv2d(64,160,1),nn.PixelShuffle(4))
 def forward(self,x,z):
    a=center(x)[0];b,m,s=center(z)
    y0=F.interpolate(b,scale_factor=4,mode='bicubic',align_corners=False)
    y=y0+self.net(T.cat([F.pixel_unshuffle(a,4),b],dim=1))
    return (y+up(b-measure(y,self.k)))*s+m
def train():
 data=list(load('train.parquet'));x,y=[T.cat([v[i] for v in data]) for i in [0,1]]
 open('train_ids.txt','w').write('\n'.join(n for v in data for n in v[2]))
 del data
 for k in [128,256]:
    model=Model(k)
    opt=T.optim.AdamW(model.parameters(),lr=.002)
    epochs=7
    sched=T.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    for e in range(epochs):
        start=time.perf_counter();errors=[]
        for i in T.randperm(len(x)).split(24):
            a=x[i];b=y[i];z=measure(b,k)
            opt.zero_grad();pred=model(a,z)
            loss=(((pred-b)/center(z)[2].clamp(min=40)).square().mean((1,2,3))+1e-6).sqrt().mean()
            loss.backward();T.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
            errors.append(loss.item())
        sched.step()
        print(k,e,len(x),np.mean(errors),time.perf_counter()-start,resource.getrusage(0).ru_maxrss,flush=True)
        T.save(model.state_dict(),f'net{k}.pt')
if __name__=='__main__':train()

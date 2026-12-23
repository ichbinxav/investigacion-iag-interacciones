from spectral import *
def avg(x,k):return F.avg_pool2d(x,k)
def resize(x):return F.interpolate(x,size=64,mode='bicubic',align_corners=False)
def sense(y):
 n=y[:,4:5];s=avg(y[:,8:9],2)
 z=T.cat([avg(y[:,:4],4),avg(n,4),avg(y[:,5:8],4),avg(s,2),avg(y[:,9:],4)],1)
 return n,s,z
def predict(model,q):
 n,s,z=q
 p=model(T.cat([n,resize(s),resize(z[:,1:2])],1),z)
 return T.cat([p[:,:4],n,p[:,5:8],p[:,8:9]+F.interpolate(s-avg(p[:,8:9],2),scale_factor=2),p[:,9:]],1)
if __name__=='__main__':
 model=Model(256);model.load_state_dict(T.load('net256.pt',weights_only=True))
 opt=T.optim.AdamW(model.parameters(),lr=.0015)
 sch=T.optim.lr_scheduler.CosineAnnealingLR(opt,4)
 y=T.cat([v[1] for v in load('train.parquet')])
 for e in range(3):
    t=time.time();losses=[]
    for i in T.randperm(len(y)).split(32):
        b=y[i];q=sense(b);p=predict(model,q)
        loss=(((p-b)/center(q[-1])[2].clamp(min=40)).square().mean((1,2,3))+1e-6).sqrt().mean()
        opt.zero_grad();loss.backward();T.nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();losses.append(loss.item())
    sch.step();print(e,np.mean(losses),time.time()-t,flush=True);T.save(model.state_dict(),'xl47.pt')

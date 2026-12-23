from run import *
T.set_num_threads(2)
def split(files,part):
 names=set(open(part+'.txt').read().splitlines())
 for file in files:
    for x,y,n,_ in load(file+'.parquet'):
        ids=[i for i,v in enumerate(n) if v.split('/')[-1].replace('.tif','.jpg') in names]
        if ids:yield x[ids],y[ids],[n[i] for i in ids],None
import itertools;data=list(itertools.islice(split(["train"],"train"),20));x,y=[T.cat([v[i] for v in data]) for i in [0,1]]
del data
print(len(x),flush=True)
for k in ['full','half']:
 T.manual_seed(47);model=Model(256)
 opt=T.optim.AdamW(model.parameters(),lr=.002);sch=T.optim.lr_scheduler.CosineAnnealingLR(opt,3)
 for e in range(3):
    losses=[]
    for i in T.randperm(len(y)).split(32):
        b=y[i];q=sense(b);p=predict(model,q) if k=='half' else model(x[i],q[-1])
        loss=(((p-b)/center(q[-1])[2].clamp(min=40)).square().mean((1,2,3))+1e-6).sqrt().mean()
        opt.zero_grad();loss.backward();T.nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();losses.append(loss.item())
    sch.step();print(k,e,np.mean(losses),flush=True)
 T.save(model.state_dict(),'geo'+k+'.pt')
with T.no_grad(),open('geo.csv','w') as f:
 m=read('geofull');h=read('geohalf');w=csv.writer(f);w.writerow(['name','method','rmse','angle','peak'])
 for x,y,names,_ in split(['test','v0','v1'],'test'):
    q=sense(y);p=predict(h,q)
    for k,r in [('full',m(x,q[-1])),('base',p),('adaptive',adapt(p,y,'auto')),('fixed',adapt(p,y,'fixed'))]:
        w.writerows(zip(names,[k]*len(x),*[v.tolist() for v in stats(r,y)]))

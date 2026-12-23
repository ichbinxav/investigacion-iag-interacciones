from spectral import *
import csv,os
@T.no_grad()
def main():
 trained={}
 for k in (128,256):
    m=Model(k);m.load_state_dict(T.load(f'net{k}.pt',map_location='cpu',weights_only=True));trained[k]=m.eval()
 seen=set(open('train_ids.txt').read().splitlines());test=set()
 lines=[];times={}
 for x,y,names,labels in load('test.parquet'):
    assert not set(names)&seen;assert not set(names)&test;test.update(names)
    output={}
    for k in (256,128):
        t=time.perf_counter();z=measure(y,k)
        times['read'+str(k)]=times.get('read'+str(k),0)+time.perf_counter()-t
        def add(m,p):
            nonlocal t
            h=m+str(k);times[h]=times.get(h,0)+time.perf_counter()-t
            err=(measure(p,k)-z).abs().max()
            assert err<.05,(h,err)
            output[h]=p
            t=time.perf_counter()
        t=time.perf_counter();add('mean',up(z))
        # Bicubic interpolation on each axis using the actual low-resolution samples.
        if k==256:r=F.interpolate(z,size=(64,64),mode='bicubic',align_corners=False)
        else:
            r=T.empty_like(output['mean128'])
            r[:,::2]=F.interpolate(z[:,::2,:,::2],size=(64,64),mode='bicubic',align_corners=False)
            r[:,1::2]=F.interpolate(z[:,1::2,::2,:],size=(64,64),mode='bicubic',align_corners=False)
        add('cubic',r+up(z-measure(r,k)))
        # Gray linear detail injection using exactly the same group means.
        g=x.mean(1,keepdim=True).expand(-1,10,-1,-1);gx=measure(g,k)
        b=gx-gx.mean((2,3),keepdim=True)
        s=(b*(z-z.mean((2,3),keepdim=True))).sum((2,3),keepdim=True)/b.square().sum((2,3),keepdim=True).clamp(min=1)
        add('detail',up(z)+s*(g-up(gx)))
        add('cnn',trained[k](x,z))
    # Extra stringent comparison, counting the RGB guide. Fresh low-resolution measurements only.
    t=time.perf_counter()
    xhalf=T.cat([F.interpolate(F.avg_pool2d(x[:,j:j+1],(2,1) if j==1 else (1,2)),size=(64,64),mode='bicubic',align_corners=False) for j in range(3)],dim=1)
    add('total',trained[128](xhalf,z))
    for h,p in output.items():
        a=p.double();b=y.double()
        rmse=((a-b).square().mean((1,2,3))).sqrt()
        cos=(a*b).sum(1)/((a.norm(dim=1)*b.norm(dim=1)).clamp(min=1e-10))
        sam=T.rad2deg(T.acos(cos.clamp(-1,1))).mean((1,2))
        for i,name in enumerate(names):lines.append((name,labels[i],h,float(rmse[i]),float(sam[i])))
 assert len(test)==2713
 with open('test_results.csv','w') as f:
    w=csv.writer(f);w.writerow(['name','category','method','rmse','sam']);w.writerows(lines)
 print(len(test),times,resource.getrusage(0).ru_maxrss)
if __name__=='__main__':main()

from run import *
T.set_num_threads(1)
@T.no_grad()
def main():
 h=read('xl47')
 with open('limited.csv','w') as f:
    w=csv.writer(f);w.writerow(['name','method','rmse','angle','peak','uncertainty'])
    for file in ['test','v0','v1']:
     for x,y,names,_ in load(file+'.parquet'):
        q=sense(y);p=predict(h,q)
        def record(k,r,u):
            w.writerows(zip(names,[k]*len(y),*[v.tolist() for v in stats(r,y)],u.tolist()))
        # 4096+9*1024+1536=14848. Additional readings obtained from nested grids.
        u=(p-up(q[-1])).square().mean((1,2,3)).sqrt()
        s=avg(y,2)
        r=p+F.interpolate(s-avg(p,2),scale_factor=2)
        for j in [3,5,6]:
            delta=(avg(y[:,j:j+1,:,::4],(2,1))-avg(r[:,j:j+1,:,::4],(2,1))).repeat_interleave(2,2).squeeze(1)
            r[:,j,:,::4]+=delta
            r[:,j,:,1::4]+=2*(s[:,j,:,::2]-avg(r[:,j:j+1],2)[:,0,:,::2]).repeat_interleave(2,1)
        record('nested_full',r,u)
        # 6*1024+4*256
        a=resize(q[-1]);a+=up(q[-1]-avg(a,4))
        for j in [2,3,4,5,8,9]:
            b=resize(s[:,j:j+1]);a[:,j:j+1]=b+F.interpolate(s[:,j:j+1]-avg(b,2),scale_factor=2)
        record('uniform',a,u)
if __name__=='__main__':main()

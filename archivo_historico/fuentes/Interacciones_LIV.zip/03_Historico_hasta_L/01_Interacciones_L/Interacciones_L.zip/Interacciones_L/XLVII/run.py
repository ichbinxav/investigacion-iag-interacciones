from engine import *
import csv,os
def read(m):
 model=Model(256);model.load_state_dict(T.load(m+'.pt',weights_only=True));return model.eval()
def adapt(p,y,mode):
 # select 256 half-block means, horizontal or vertical, based only on predictions
 idx=[0,1,2,3,5,6,7,9]
 def blocks(v):
    return v[:,idx].reshape(len(v),8,16,4,16,4).transpose(3,4).reshape(len(v),2048,16)
 a=blocks(p)
 signs=T.tensor([[1.]*8+[-1.]*8,[1.,1.,-1.,-1.]*4])
 scores=(a@signs.T).abs()
 if mode=='fixed': ids=T.arange(0,2048,8).expand(len(y),-1);d=T.zeros_like(ids)
 else:
    vals,axes=scores.max(-1);ids=vals.topk(256).indices;d=axes.gather(1,ids)
 rows=T.arange(len(y))[:,None];mask=signs[d]
 def query(raw):return (blocks(raw)[rows,ids]*(mask>0)).sum(-1)/8
 err=query(y)-query(p)
 a[rows,ids]+=err[:,:,None]*mask
 r=p.clone();r[:,idx]=a.reshape(len(p),8,16,16,4,4).transpose(3,4).reshape(len(p),8,64,64)
 assert (query(r)-query(y)).abs().max()<.05
 return r
def stats(p,y):
 a=p.double();b=y.double()
 return ((a-b).square().mean((1,2,3)).sqrt(),T.rad2deg(T.acos(((a*b).sum(1)/(a.norm(dim=1)*b.norm(dim=1)).clamp(min=1e-10)).clamp(-1,1))).mean((1,2)),(a-b).abs().flatten(1).amax(1))
@T.no_grad()
def main():
 m=read('net256');h=read('xl47');times={}
 seen=set(); hashes=set()
 for x,y,names,_ in load('train.parquet'):
    seen.update(names);hashes.update(hashlib.sha256(v.numpy()).digest() for v in T.cat([x,y],1))
 sp=set(open('test.txt').read().splitlines())
 def key(n):return n.split('/')[-1].replace('.tif','.jpg')
 print('training in spatial test',sum(key(n) in sp for n in seen),flush=True)
 with open('scores.csv','w') as f:
    w=csv.writer(f);w.writerow(['set','name','label','method','rmse','angle','peak'])
    for file in sys.argv[1:]:
     for x,y,names,labels in load(file+'.parquet'):
        assert not seen.intersection(names);seen.update(names)
        for v in T.cat([x,y],1):
            sig=hashlib.sha256(v.numpy()).digest();assert sig not in hashes;hashes.add(sig)
        def run(k,fn):
            t=time.perf_counter();p=fn();times[k]=times.get(k,0)+time.perf_counter()-t
            assert (avg(p,4)-avg(y,4)).abs().max()<.05
            w.writerows(zip([file]*len(x),names,labels,[k]*len(x),*[v.tolist() for v in stats(p,y)]))
            return p
        run('full',lambda:m(x,avg(y,4)))
        q=sense(y)
        p=run('base',lambda:predict(h,q))
        run('fixed',lambda:adapt(p,y,'fixed'))
        run('adaptive',lambda:adapt(p,y,'auto'))
        run('transfer',lambda:adapt(predict(m,q),y,'auto'))
     f.flush();print(file,times,resource.getrusage(0).ru_maxrss,flush=True)
if __name__=='__main__':main()

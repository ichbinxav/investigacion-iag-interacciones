from run import *
def guard(y):
 a=y[:,[0,1,2,3,5,6,7,9]].mean(1,keepdim=True)
 return (avg(a[:,:,::2,::2],2)+avg(a[:,:,1::2,1::2],2))/2
@T.no_grad()
def main():
 h=read('xl47');m=read('net256')
 rng=np.random.default_rng(47)
 with open('rare.csv','w') as f:
    w=csv.writer(f);w.writerow(['name','type','band','full','base','adaptive','guard','full_local','adaptive_local'])
    for j,(x,y,names,_) in enumerate(load('v0.parquet')):
        if j==10:break
        i=T.arange(len(y));b=T.tensor(rng.integers(10,size=len(y)));r=T.tensor(rng.integers(64,size=len(y)));c=T.tensor(rng.integers(32,size=len(y))*2)
        def run(a):
            q=sense(a);p=predict(h,q)
            return m(x,q[-1]),p,adapt(p,a,'auto'),guard(a)
        ref=run(y)
        for k in ['single','pair']:
            z=y.clone();z[i,b,r,c]+=512
            if k=='pair':z[i,b,r,c+1]-=512
            d=[u-v for u,v in zip(run(z),ref)]
            hit=[v.abs().flatten(1).amax(1)>.1 for v in d]
            w.writerows(zip(names,[k]*len(y),b.tolist(),*[v.int().tolist() for v in [*hit[:3],hit[1]|hit[3],d[0][i,b,r,c]>=256,d[2][i,b,r,c]>=256]]))
if __name__=='__main__':main()

from xli import solve
from xl import measure,repeat
from engine import acquire,complete
from motor import lower
from core import train
from collections import deque
import numpy as np,csv,random
def route(n,ask,mode,m,kind):
    if kind=='repeat':
        r=2
        def get(i,j):
            nonlocal r
            a=[0,0]
            while max(a)<=r:a[ask(i,j)]+=1
            r-=min(a);return int(a[1]>a[0])
        return acquire(n,get,mode,m)
    width,anchor={'XL':(128,False),'XLI':(32,True),'fast':(16,False),'anchor':(128,True)}[kind]
    return solve(n,ask,mode,m,2,width,anchor)
def sim(x,mode,m,kind,flips):
    log=[]
    def ask(i,j):
        assert 0<=i<j<=len(x) and j-i<=16
        b=int(any(x[i:j]))^(len(log) in flips);log.append((i,j,b));return b
    y=route(len(x),ask,mode,m,kind)
    if y!=x:raise AssertionError()
    return len(log),y,{k for k,(i,j,b) in enumerate(log) if int(any(y[i:j]))!=b}
def data():
    for name,file,key,t in [('diamonds','diamonds','price',10000),('rain','2015_06_30_precipitation','Globvalue',.5),('taxis','taxis','total',40),('planets','planets','number',3),('cities','2014_us_cities','pop',100000),('sp500','sp500','price',1400),('jobs','us-employment','nonfarm_change',200)]:
        a=[int(float(r[key])>t) for r in csv.DictReader(open(file+'.csv'))]
        yield name,a
modes=['tree',(16,1),(8,1),(1,1),(16,16),(16,2),(4,1)]
kinds=['XLI','XL','repeat','fast','anchor']
def bench():
    rng=random.Random(42)
    with open('shuffle.csv','w') as f:
        w=csv.writer(f);w.writerow(['name','scenario','n','positive','lower',*kinds,'XLII','observed_flips','policyfloor'])
        for label,row in data():
            random.Random(420).shuffle(row)
            history=deque(maxlen=32);cost=np.zeros(len(modes));scores=np.zeros((5,5));stats=np.zeros((5,8),dtype=int)
            for i in range(0,len(row),128):
                x=row[i:i+128]
                if i%2048==0:m=train(history)
                mode=modes[int(cost.argmin())]
                n=len(x);cases=[(),(0,1),rng.sample(range(3*((n+15)//16)),2),rng.sample(range(max(2,n)),2)]
                cases.append(cases[(i//(128*8))%4])
                for j,flips in enumerate(cases):
                    k=int(scores[j].argmin())
                    q,y,seen=sim(x,mode,m,kinds[k],flips)
                    estimated=[sim(y,mode,m,t,seen)[0] for t in kinds]
                    scores[j]=.75*scores[j]+estimated
                    actual=estimated if seen==set(flips) else [sim(x,mode,m,t,flips)[0] for t in kinds]
                    assert q==actual[k]
                    stats[j]+=actual+[q,len(seen),min(actual)]
                cost=.9*cost+np.array([measure(y,t,m,2)[0] for t in modes])
                history.append(y)
            lb=sum(3*lower(row[i:i+128]) for i in range(0,len(row),128))
            for nm,r in zip(['clean','burst','early','window','drift'],stats):w.writerow([label,nm,len(row),sum(row),lb,*r])
            print(label,stats,flush=True);f.flush()
if __name__=='__main__':bench()

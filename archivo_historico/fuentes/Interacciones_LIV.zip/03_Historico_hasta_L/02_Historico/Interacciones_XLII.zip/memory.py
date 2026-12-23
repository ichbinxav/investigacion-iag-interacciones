from test42 import *
import sys
def compare(mix):
 rng=random.Random(42)
 for label,row in data():
    if mix:random.Random(420).shuffle(row)
    hist=deque(maxlen=32);cost=np.zeros(7);scores=np.zeros((5,4,5));reg=np.zeros((5,4))
    total=np.zeros((5,6),int)
    for i in range(0,len(row),128):
        x=row[i:i+128]
        if i%2048==0:m=train(hist)
        mode=modes[int(cost.argmin())];n=len(x)
        cases=[(),(0,1),tuple(rng.sample(range(3*((n+15)//16)),2)),tuple(rng.sample(range(max(2,n)),2))]
        cases.append(cases[(i//1024)%4])
        for j,flips in enumerate(cases):
            actions=scores[j].argmin(axis=1)
            k=actions[reg[j].argmin()]
            q,y,seen=sim(x,mode,m,kinds[k],flips)
            vals=np.array([sim(y,mode,m,t,seen)[0] for t in kinds])
            reg[j]=.8*reg[j]+vals[actions]
            scores[j]=np.array([.75,0,.4,.95])[:,None]*scores[j]+vals
            truth=vals if seen==set(flips) else np.array([sim(x,mode,m,t,flips)[0] for t in kinds])
            total[j]+=[q,*truth[actions],truth.min()]
        cost=.9*cost+np.array([measure(y,t,m,2)[0] for t in modes]);hist.append(y)
    for name,r in zip(['clean','burst','early','window','drift'],total):w.writerow([mix,label,name,*r])
    f.flush()
with open('memory.csv','w') as f:
 w=csv.writer(f);w.writerow('shuffle source scenario auto replay75 replay0 replay40 replay95 floor'.split())
 for s in (False,True):compare(s)

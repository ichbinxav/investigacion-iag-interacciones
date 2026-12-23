from xli import replay
from core import train
from motor import lower
from xl import measure,repeat
import csv,json,random,numpy as np
from collections import deque
def records(file,col,t):
    with open(file+'.csv') as f:
        return [int(float(r[col])>t) for r in csv.DictReader(f) if r[col] not in ('','NA','-','null')]
def data():
    yield 'rain',records('seattle-weather','precipitation',20)
    yield 'temp',records('2016-weather-data-seattle','Max_TemperatureC',28)
    yield 'wind',records('wind_speed_laurel_nebraska','10 Min Sampled Avg',25)
    yield 'stocks',records('stocks','price',100)
    yield 'routes',records('2011_february_aa_flight_paths','cnt',300)
    yield 'flights',[int(float(v['delay'])>60) for v in json.load(open('flights.json')) if v['delay'] is not None]
modes=['tree',(16,1),(8,1),(1,1),(16,16),(16,2),(4,1)]
rng=random.Random(41)
with open('results2.csv','w') as f:
 w=csv.writer(f);w.writerow('data scenario n positives lower XL repeat XLI no_anchor whole oracle_policy'.split())
 for label,row in data():
    score=np.zeros((4,5));nt=np.zeros((4,5));used=[0]*4
    cost=np.zeros(7);h=deque(maxlen=32);s=np.zeros((4,9),dtype=int)
    for i in range(0,len(row),128):
        x=row[i:i+128]
        if i%2048==0:m=train(h)
        mode=modes[int(cost.argmin())]
        for j,flips in enumerate([(),(0,1),tuple(rng.sample(range(3*((len(x)+15)//16)),2)),tuple(rng.sample(range(max(2,len(x))),2))]):
            arm=np.argmin(np.where(nt[j]<3,-1e9+nt[j],score[j]/np.maximum(nt[j],1)-.08/np.sqrt(np.maximum(nt[j],1))))
            old,_,y,_=measure(x,mode,m,2,flips)
            rep=repeat(x,mode,m,2,flips)
            a=replay(x,mode,m,flips);b=replay(x,mode,m,flips,32,False);c=replay(x,mode,m,flips,128)
            bill=[old,rep,a,b,c][arm];used[j]+=bill;score[j,arm]+=bill/len(x);nt[j,arm]+=1
            s[j]+=[len(x),sum(x),3*lower(x),old,rep,a,b,c,min(a,b,c,rep,old)]
        cost=.9*cost+np.array([measure(y,t,m,2)[0] for t in modes]);h.append(y)
    print("BANDIT",label,used,flush=True)
    for nm,r in zip(['clean','burst','early','window'],s):w.writerow([label,nm,*r])
    f.flush();print(label,s,flush=True)

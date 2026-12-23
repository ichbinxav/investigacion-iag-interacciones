import sys,json,numpy as np,random
from types import SimpleNamespace
from group_testing.group_selectors.split import SplitSelector,SplitPositive
sys.path.insert(0,'Teoria')
from guard44 import run
from replay import choose
rng=random.Random(45)
mix=json.load(open('Teoria/prefix1.json'))
blocks=np.fromfile('Motor/series.bin',dtype='<f8').reshape(-1,128,2)[:,:,1].astype(int)
def decode(a,b,read,pos=False):
 if not pos and not read(a,b):return []
 if b-a==1:return [a]
 m=(a+b)//2;l=decode(a,m,read)
 return l+decode(m,b,read,not l)
def google(groups,how,read):
 s=SplitPositive(how); hits=[]
 while len(groups):
    todo=[]
    for mask in groups:
        a=np.flatnonzero(mask);assert a[-1]-a[0]+1==len(a)
        if read(a[0],a[-1]+1):
            if len(a)==1:hits.append(a[0])
            else:todo.append(mask)
    if not todo:break
    groups=np.array(s._split_groups(np.array(todo)))
 return hits
groups={k:np.asarray(SplitSelector(split_factor=128//k).get_groups(None,SimpleNamespace(num_patients=128,max_group_size=16))) for k in (4,8,16)}
rows=[]
for y in blocks:
 row=[]
 for kind in ['g2','gall','infer','xl44']:
    for k in ([4,8,16] if kind!='xl44' else [16]):
        q=0
        def read(i,j):
            global q
            q+=1;assert j-i<=16
            return int(y[i:j].any())
        if kind.startswith('g'):h=google(groups[k],2 if kind=='g2' else None,read)
        if kind=='infer':h=sum([decode(i,i+k,read) for i in range(0,128,k)],[])
        if kind=='xl44':h=np.flatnonzero(run(128,1,choose(mix,rng),read))
        assert np.array_equal(sorted(h),np.flatnonzero(y))
        row.append(q)
 rows.append(row)
a=np.array(rows)
idx=np.argmin(np.vstack([np.zeros(4),a[:-1,6:].cumsum(0)]),axis=1);idx[0]=2
b=a[np.arange(len(a)),idx+6]
print(len(a),blocks.sum(),a.sum(0),b.sum())
np.savetxt('or.csv',np.c_[a,b],delimiter=',',fmt='%d',header='g2_4,g2_8,g2_16,gall4,gall8,gall16,inf4,inf8,inf16,prefix,online')

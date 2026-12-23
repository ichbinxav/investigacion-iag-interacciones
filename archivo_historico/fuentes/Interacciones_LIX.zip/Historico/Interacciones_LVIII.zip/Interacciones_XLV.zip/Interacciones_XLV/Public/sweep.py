exec(open('compareOR.py').read().split('groups={k:')[0])
from functools import lru_cache
@lru_cache(None)
def parts(i,j,k):
 m=np.zeros((1,128),bool);m[0,i:j]=True
 return [tuple(np.flatnonzero(t)[[0,-1]]) for t in np.array(SplitPositive(k)._split_groups(m))]
def trial(y,g,k):
 q=0;hits=[]
 def test(i,j):
    nonlocal q
    q+=1
    if y[i:j].any():
        if j==i+1:hits.append(i)
        else:
            for a,b in parts(i,j,k):test(a,b+1)
 for u,v in g:test(u,v+1)
 assert sorted(hits)==list(np.flatnonzero(y))
 return q
rows=[]
for size in range(2,17):
 s=SimpleNamespace(num_patients=128,max_group_size=16)
 groups=np.asarray(SplitSelector(split_factor=(127+size)//size).get_groups(None,s))
 g=[tuple(np.flatnonzero(t)[[0,-1]]) for t in groups]
 for k in (2,None):
    v=[trial(y,g,k) for y in blocks]
    rows.append(v);print(size,k,sum(v),flush=True)
np.savetxt('sweep.csv',np.array(rows).T,delimiter=',',fmt='%d')

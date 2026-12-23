"""Conservative routing for a shadow-mode pilot. No document text logged."""
from controller import Selector,net
from retrieval import length
import time,math
class Pilot:
 def __init__(self):self.select=Selector().select
 def route(self,q,titles,bodies,*,approved=False,price=0,cpu_hour=0,overhead=0):
    if not q.strip() or len(titles)!=len(bodies) or not titles:raise ValueError('input')
    if not all(math.isfinite(x) and x>=0 for x in (price,cpu_hour,overhead)):raise ValueError('cost')
    start=time.perf_counter();docs=[t+'\n'+d for t,d in zip(titles,bodies)]
    all_=list(range(len(docs)))
    def count(j):return length(q+'\n'+'\n'.join(docs[i] for i in j))
    full=count(all_);ix=all_;status='full'
    if approved and 2<=len(docs)<=10 and all(t.strip() for t in titles) and all(b.strip() for b in bodies):
        ix,z=self.select(q,titles,docs)
        if z is None or not ix:ix=all_
    used=count(ix);elapsed=time.perf_counter()-start
    if net(full,used,price,elapsed,cpu_hour,overhead)<=0:ix=all_;used=full
    if used<full:status='statistical'
    return dict(indices=ix,status=status,tokens=used,baseline=full,seconds=elapsed,estimate=net(full,used,price,elapsed,cpu_hour,overhead))
if __name__=='__main__':
 a=Pilot();d=['alpha','beta'];t=['A','B']
 assert a.route('q',t,d)['indices']==[0,1]
 assert a.route('q',['A','A'],d,approved=True,price=1)['indices']==[0,1]
 assert a.route('q',t,d,approved=True,price=0)['status']=='full'
 from core import Policy,choose,partition_bounds
 assert choose([Policy('unsafe',0,0,0,0,None)],1,1,1) is None
 assert partition_bounds([4,3],{0:2},{1:1},1)==(1,5)
 print('OK')

import numpy as np,heapq
def solve(l,u,read,k):
    order=np.argsort(-u,kind='stable')
    known={}; heap=[]; ids=[]; p=0
    def front():
        a=(u[order[p]],-int(order[p])) if p<len(u) else (-np.inf,0)
        b=(-heap[0][0],-heap[0][1]) if heap else (-np.inf,0)
        return max(a,b)
    while len(ids)<k:
        i=-front()[1]
        if i in known:
            heapq.heappop(heap);ids.append(i);continue
        p+=1
        if (l[i],-i)>front():
            ids.append(i);continue
        v=read(i)
        assert l[i]<=v<=u[i]
        known[i]=v;heapq.heappush(heap,(-v,i))
    # Audit. For skipped winners exact values are unavailable. Bound only.
    return ids,len(known),front()
def minimum(l,u,x,ids,ext):
    dp=[(ext,0)]
    for i in reversed(ids):
        new=[]
        for a,b,c in [(l[i],u[i],0),(x[i],x[i],1)]:
            feasible=[cost for key,cost in dp if (a,-i)>key]
            if feasible:new.append(((b,-i),min(feasible)+c))
        dp=new
    return min(cost for key,cost in dp)

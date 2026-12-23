from xl import marg
from engine import acquire,complete
def solve(n,reader,mode,m,f=2,width=32,anchor=True):
    out=[];r=f
    for start in range(0,n,width):
        size=min(width,n-start);log=bytearray();hist=[]
        def ask(i,j):
            z=reader(start+i,start+j)
            log.extend((i,j,z));return z
        def get(i,j):
            nonlocal r
            if anchor and start==0 and not hist:
                c=[0,0]
                while max(c)<=r:c[ask(i,j)]+=1
                z=int(c[1]>r)
                hist.extend([(i,j,z)]*(r+1));r-=min(c)
                log.clear();log.extend(bytes((i,j,z))*(r+1))
            else:
                z=ask(i,j);hist.append((i,j,z))
            return z
        y=acquire(size,get,mode,m)
        if r==0:out.extend(y);continue
        for i,j,z in list(complete(y,hist,r)):ask(i,j)
        while True:
            d,c=marg(size,log)
            if d>r:raise ValueError('incompatible')
            amb=[i for i in range(size) if max(c[2*i:2*i+2])<=r]
            if not amb:break
            i=amb[0];ask(i,i+1)
        out.extend(int(c[2*i]>r) for i in range(size));r-=d
    return out
def replay(x,mode,m,flips,width=32,anchor=True):
    q=0
    def ask(i,j):
        nonlocal q
        assert 0<=i<j<=len(x) and j-i<=16
        ans=int(any(x[i:j]))^(q in flips);q+=1
        return ans
    if solve(len(x),ask,mode,m,2,width,anchor)!=x:raise AssertionError()
    return q

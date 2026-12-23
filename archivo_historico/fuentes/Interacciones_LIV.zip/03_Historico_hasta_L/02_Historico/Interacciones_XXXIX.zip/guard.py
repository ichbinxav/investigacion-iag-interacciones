def guard(x,flip=-1):
    n=len(x);cap=2*n+1+n//16;cost=0;y=[];safe=False
    def ask(i,j):
        nonlocal cost
        cost+=1
        return int(any(x[i:j]))^(cost-1==flip)
    while len(y)<n:
        i=len(y);r=n-i
        if safe:y.append(ask(i,i+1));continue
        if r>=2 and cost+2*r+2<=cap and (not y or not y[-1]):
            j=min(i+16,n)
            if not ask(i,j):
                if not ask(i,j):y.extend([0]*(j-i));continue
                safe=True;continue
        a=ask(i,i+1)
        if ask(i,i+1)!=a:
            safe=True;a=ask(i,i+1)
        y.append(a)
    assert cost<=cap and y==x
    return cost
if __name__=='__main__':
    from itertools import product
    count=0
    for n in range(1,11):
        for x in product((0,1),repeat=n):
            for i in range(guard(list(x))):guard(list(x),i);count+=1
    for n in range(16,129):
        for x in [[0]*n,[1]*n,[i%2 for i in range(n)],[int(i==n//2) for i in range(n)]]:
            for i in range(guard(x)):guard(x,i);count+=1
    print(count)

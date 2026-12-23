def guard(x,f,flips=()):
    n=len(x);q=0;r=f;y=[];cap=(f+1)*n+f+n//16
    def ask(i,j):
        nonlocal q
        z=int(any(x[i:j]))^(q in flips);q+=1;return z
    while len(y)<n:
        i=len(y);left=n-i
        if left>=max(2,r) and q+(r+1)*left+r+1<=cap and (not y or not y[-1]):
            j=min(n,i+16);k=0
            while k<=r and not ask(i,j):k+=1
            if k>r:y.extend([0]*(j-i));continue
            if k:r-=1
        c=[0,0]
        while max(c)<=r:c[ask(i,i+1)]+=1
        r-=min(c);y.append(int(c[1]>c[0]))
    assert x==y and q<=cap
    return q
if __name__=='__main__':
    from random import Random
    gen=Random(40)
    for n in range(1,129):
        for f in range(1,6):
            for _ in range(30):
                x=[gen.randrange(2) for i in range(n)]
                flips=gen.sample(range(max(f,n)),f)
                guard(x,f,flips)
    print('guard',128*5*30)

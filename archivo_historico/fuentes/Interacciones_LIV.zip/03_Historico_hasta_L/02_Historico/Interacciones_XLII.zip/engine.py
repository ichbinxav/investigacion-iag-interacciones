from core import complete,decode
def mask(i,j):return (1<<j)-(1<<i)
def possible(n,log):
    # When a positive is covered by negatives the error lies in this conflict.
    allbits=(1<<n)-1
    pos=[];neg=[];zeros=0
    for k,(i,j,z) in enumerate(log):
        m=mask(i,j)
        if z:pos.append((k,m))
        else:neg.append((k,m));zeros|=m
    key,p=next((k,m) for k,m in pos if not m&~zeros)
    suspects=[key]+[k for k,m in neg if m&p]
    ones=allbits;maybe=0;ok=0
    for e in suspects:
        forbidden=0;required=[];must=0
        for k,(i,j,z) in enumerate(log):
            if z^(k==e):required.append(mask(i,j))
            else:forbidden|=mask(i,j)
        for q in required:
            r=q&~forbidden
            if not r:break
            if r&(r-1)==0:must|=r
        else:
            ones&=must;maybe|=allbits^forbidden;ok+=1
    if not ok:raise ValueError('inconsistent')
    return ones,maybe
def repair(n,log,ask):
    lo,hi=possible(n,log); y=[lo>>i&1 for i in range(n)]
    i=0
    while i<n:
        if not (hi^lo)>>i&1:i+=1;continue
        j=i+1
        while j<min(n,i+16) and not lo>>j&1:j+=1
        if not ask(i,j):i=j;continue
        while i+1<j:
            k=(i+j)//2
            if ask(i,k):j=k
            else:i=k
        y[i]=1;i+=1
    return y
def acquire(n,ask,mode,model):
    if mode=='tree':return decode(n,ask,model)
    y=[]
    while len(y)<n:
        i=len(y);b=mode[1] if y and y[-1] else mode[0];j=min(n,i+b)
        if not ask(i,j):y.extend([0]*(j-i));continue
        while j>i+1:
            k=(i+j)//2
            if ask(i,k):j=k
            else:y.extend([0]*(k-i));i=k
        y.append(1)
    return y
def trial(x,mode,model,flip=-1):
    log=[]
    def ask(i,j):
        assert 0<=i<j<=len(x) and j-i<=16
        z=int(any(x[i:j]))^(len(log)==flip);log.append((i,j,z));return z
    y=acquire(len(x),ask,mode,model);a=len(log)
    for i,j,z in list(complete(y,log,1)):
        if ask(i,j)!=z:
            y=repair(len(x),log,ask);break
    assert y==x
    return a,len(log),y

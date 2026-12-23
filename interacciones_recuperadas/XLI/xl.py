from engine import acquire,complete
from ctypes import *
lib=CDLL('./dp.so')
lib.solve.argtypes=[c_int,c_int,c_char_p,POINTER(c_int)]
def marg(n,log):
    a=(c_int*(2*n))()
    r=lib.solve(n,len(log)//3,bytes(log),a)
    if r<0:raise ValueError()
    return r,list(a)
def measure(x,mode,m,f,flips=(),trace=False):
    log=bytearray();hist=[]
    def ask(i,j):
        z=int(any(x[i:j]))^(len(hist) in flips);log.extend((i,j,z));hist.append((i,j,z));return z
    y=acquire(len(x),ask,mode,m);a=len(hist)
    for i,j,z in list(complete(y,hist,f)):ask(i,j)
    initial=len(hist)
    while True:
        r,v=marg(len(x),log)
        if r>f:raise ValueError('budget exceeded')
        amb=[i for i in range(len(x)) if max(v[2*i:2*i+2])<=f]
        if not amb:break
        i=amb[0]
        ask(i,i+1)
    y=[int(v[2*i]>f) for i in range(len(x))]
    if y!=x:raise AssertionError()
    return len(hist),a,y,initial
def repeat(x,mode,m,f,flips):
    q=0;r=f
    def ask(i,j):
        nonlocal q,r
        c=[0,0]
        while max(c)<=r:
            c[int(any(x[i:j]))^(q in flips)]+=1;q+=1
        r-=min(c)
        return int(c[1]>c[0])
    assert acquire(len(x),ask,mode,m)==x
    return q

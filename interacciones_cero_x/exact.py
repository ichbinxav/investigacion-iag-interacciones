"""Orden real exacto sobre los patrones IEEE-754 binary32 finitos."""
import heapq,numpy as np
def decode(bits):
    b=int(bits);e=(b>>23)&255
    if e==255:raise ValueError('NaN o infinito')
    v=b&8388607
    if e:v=(v+8388608)<<(e-1)
    return -v if b>>31 else v
def rank(w,x,k=3):
    if w.dtype!=np.float32 or x.dtype!=np.float32 or w.ndim!=2 or x.shape!=(w.shape[1],) or not 1<=k<=len(w):raise ValueError
    v=list(map(decode,x.view(np.uint32)))
    def score(i):return sum(decode(a)*b for a,b in zip(w[i].view(np.uint32),v)),-i
    return heapq.nlargest(k,range(len(w)),key=score)
if __name__=='__main__':
    from fractions import Fraction
    rng=np.random.default_rng(42)
    def draw(shape):
        bits=rng.integers(0,2**32,shape,dtype='u4')
        bits[(bits&0x7f800000)==0x7f800000]=1
        return bits.view('f')
    for _ in range(500):
        w=draw((9,13));x=draw(13)
        w[1]=w[0];w[3]=0
        scores=[sum(Fraction(float(a))*Fraction(float(b)) for a,b in zip(r,x)) for r in w]
        assert rank(w,x)==sorted(range(9),key=lambda i:-scores[i])[:3]
    M=np.finfo('f').max;s=np.float32(1e-45)
    w=np.array([[M,0,-M],[M,s,-M],[0,0,0],[0,-s,0]],'f')
    assert rank(w,np.array([M,s,M],'f'))==[1,0,2]
    print('500 casos y cancelación extrema correctos')

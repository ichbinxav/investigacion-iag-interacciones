"""Confirm band equivalence and summarize paired held-out errors without any download."""
from run import bf, wd, np, json
from compare import band, apply, global_wl
from e8 import factor, matrix, recover

def check():
 rng=np.random.default_rng(42)
 W=rng.normal(size=(512,512)).astype('f')
 X=rng.normal(size=(512,512)).astype('f')
 bits16=(W.view('<u4')>>16).astype('<u2');W=bf(bits16);ix=rng.permutation(512)
 s=np.sqrt(np.mean(X[:256]**2,axis=0)).clip(1e-8)
 a=np.clip((s/np.median(s))**.45,.25,5).astype('<f2').astype('f')
 for damp,bits in [(.12,2.5),(2,2.5),(.12,4),(None,2.5)]:
    p=factor(X[:256],damp) if damp else None
    b=band(bits16,ix,p,int(W.size*bits/8),bf,a)
    u=np.ascontiguousarray(W[:,ix])
    if not p:u*=a[ix]
    t=matrix(u,p,int(W.size*bits/8))[0]
    if not p:
        t=t[:4]+a[ix].astype('<f2').tobytes()+t[4+2*len(ix):]
        assert global_wl(np.ascontiguousarray(bits16[:,ix]),bf,a[ix],int(W.size*bits/8))==t
    assert b==t
    out=np.zeros_like(X);apply(b,X,out)
    np.testing.assert_array_equal(out, X@recover(b,W.shape).T)
 print('Four tiled encodings and decodings and global WL7 agree with the reference.')

def sensitivity(a,b):
    # All n^n ordered bootstrap resamples, merged by histogram of windows.
    # This is conditional on the observed sample and trained compression.
    from itertools import combinations_with_replacement
    from math import prod, factorial
    n=len(a)
    M=np.asarray([np.bincount(x,minlength=n)
                  for x in combinations_with_replacement(range(n),n)])
    freq=np.array([factorial(n)//prod(factorial(int(v)) for v in m) for m in M])
    assert freq.sum()==n**n
    rate=1-(M@a)/(M@b)
    order=np.argsort(rate)
    j=np.searchsorted(np.cumsum(freq[order]),np.array([.025,.975])*n**n)
    return rate[order[j]].tolist()

def results():
 records={}
 for f in sorted(wd.glob('l[12]_*.json')):
    r=json.loads(f.read_text());n=r['layer'];t=r['tag']+'_'+str(r['bits'])
    a=np.asarray(r['SSE'])[8:];b=np.asarray(r['signal'])[8:]
    assert abs(r['test']-a.sum()/b.sum())<1.e-12
    assert r['params']==3584*18944
    if 'bands' in r:assert r['bytes']==12+2*18944+2+5*37+sum(z[0] for z in r['bands'])
    assert r['bytes']*8<=r['params']*r['bits']
    records.setdefault(n,{})[t]=(a,b,r['bytes'])
    print(n,t,'nmse',r['test'],'bits',r['bpw'])
 for l,methods in records.items():
    if 'matched_2.5' in methods:
        a,b,nm=methods['matched_2.5']
        q,z,nr=methods['global7_2.5']
        np.testing.assert_array_equal(b,z)
        assert nm<=nr
        assert json.loads((wd/'manifest.json').read_text())==json.loads((wd/'matched_manifest.json').read_text())
        print(l,'matched vs global7','bytes',nm,nr,'improvement',1-a.sum()/q.sum(),'wins',int((a<q).sum()),'of',len(q),'bootstrap_range',sensitivity(a,q))
    a,b,_=methods['pooled_2.5']
    for tag in ('plain_2.5','wl7_2.5','global7_2.5','plain_4'):
        q,z,_=methods[tag]
        np.testing.assert_array_equal(b,z)
        print(l,'pooled vs',tag,'improvement',1-a.sum()/q.sum(),'wins',int((a<q).sum()),'of',len(q),'bootstrap_range',sensitivity(a,q))
if __name__=='__main__':
 check()
 results()

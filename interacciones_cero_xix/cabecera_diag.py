from init import *
from pack import unframe
import struct
head=[]
for i,sh,o,n in m.idx['embed_out.weight']:
    m.file.seek(o);b=m.file.read(n)
    assert b[:1]==b'P'
    ub,b=unframe(b[1:]);ab,b=unframe(b);assert b[:1]==b'E'
    U=np.frombuffer(ub,'<f4').astype('d');A=np.frombuffer(ab,'<f4').astype('d')
    b=b[1:];cent=struct.unpack_from('<I',b)[0];end=(cent+1)*sh[1]+sh[0]
    v=np.frombuffer(b,'<f2',end,4).astype('d');sc=v[:512];mu=v[512:1024] if cent else np.zeros(512);rs=v[-sh[0]:]
    raw=b[4+2*end:];magic,bits,c,N=struct.unpack_from('<4sBBQ',raw)
    assert c==1 and N==sh[0]*512
    span=struct.unpack_from('<H',raw,14)[0]
    if span&0x8000:sy=np.array([struct.unpack_from('<hH',raw,16+4*j)[0] for j in range(span&0x7fff)])
    else:lo=struct.unpack_from('<h',raw,16)[0];sy=np.arange(lo,lo+span)
    peak=max(abs(sy))+1
    head.append((i,sh[0],U,A,sc,mu,rs,peak))
print('peak ranges',min(h[-1] for h in head),max(h[-1] for h in head),'rscale',np.percentile(np.concatenate([h[-2] for h in head]),[0,50,100]),'a',np.percentile(np.concatenate([h[3] for h in head]),[0,50,100]),flush=True)
X=[]
for seq in np.load(iv/'fresh.npy'):
    for j in range(16):x=red.step(seq[j],j)
    X.append(x.copy())
X=np.stack(X).astype('d');floor=np.partition(W.astype('d')@X.T,-3,axis=0)[-3]
count=chunks=0
for j,x in enumerate(X):
    for i,n,U,A,sc,mu,rs,peak in head:
        h=U@x;v=x-U*h
        # exact expression ignoring FP32 residual correction rounding; diagnostic only
        bound=A*h+mu@v+rs*peak*np.sum(abs(v/sc))
        count+=np.count_nonzero(bound<floor[j]);chunks+=int(max(bound)<floor[j])
print('oracle prune rows',count/(len(X)*len(W)),'chunks',chunks,'/',len(X)*len(head))

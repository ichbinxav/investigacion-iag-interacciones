import numpy as np,struct,time,hashlib
def build(m):
    from model import unframe
    from pack import unpack
    shared=None;out=bytearray(b'IC03')
    for i,sh,o,n in m.idx['embed_out.weight']:
        m.file.seek(o);data=m.file.read(n)
        assert data[:1]==b'P'
        u,b=unframe(data[1:]);a,b=unframe(b)
        assert b[:5]==b'E'+bytes(4) and len(u)==2048 and len(a)==4*sh[0]
        if shared is None:
            shared=u+b[:1029];out.extend(shared)
        assert shared==u+b[:1029]
        out.extend(struct.pack('<II',sh[0],len(b)-1029));out.extend(a);out.extend(b[1029:])
    return out

def decode(blob):
    from pack import unpack
    assert blob[:4]==b'IC03'
    u=np.frombuffer(blob,'<f4',512,4).copy()
    prefix=bytes(blob[2052:3081])
    pos=3081
    codes=[];meta=[];digest=hashlib.sha256()
    while pos<len(blob):
        k,l=struct.unpack_from('<II',blob,pos);pos+=8
        a=np.frombuffer(blob,'<f4',k,pos);pos+=4*k
        b=prefix+bytes(blob[pos:pos+l]);pos+=l
        base=unpack((k,512),b)
        row=np.frombuffer(b,'<f2',k,1029).astype('f')/2
        q=base/row[:,None]
        assert np.isfinite(q).all() and np.max(abs(q))<128 and np.all(q==np.rint(q))
        d=a-(base@u[:,None]).ravel()
        w=base+d[:,None]*u
        digest.update(w.tobytes())
        e=w.astype('d')-base.astype('d')-d[:,None].astype('d')*u
        meta.append(np.column_stack([row,np.linalg.norm(e,axis=1),np.linalg.norm(base.astype('d'),axis=1),d]))
        codes.append(q.astype('i1'))
    assert pos==len(blob)
    Q=np.vstack(codes)
    return u,Q,np.vstack(meta),Q.sum(1,dtype='i4'),digest.hexdigest()

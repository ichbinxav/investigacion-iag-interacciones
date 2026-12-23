from make import *
m=Model(70,'b25');o=Writer(70,'repair')
o.add('_order',0,[0],z(order.astype('<u2').tobytes()))
assert np.array_equal(order,np.argsort(m.mapping))
for k,arr in m.idx.items():
 for i,sh,off,n in arr:
    m.file.seek(off);data=m.file.read(n)
    if k=='embed_out.weight' and data[:1]==b'P' and data[-1:]==b'Z':
        _,rest=unframe(data[1:]);_,rem=unframe(rest)
        if rem==b'Z':
            mat=np.memmap(src.path,offset=src.idx[k][0][2],dtype='<f2',mode='r',shape=(50304,512))
            w=mat[order[i:i+sh[0]]].astype('f')
            data=data[:-1]+scalar(w-(w@u.T)@u,2);print(i,len(data))
    o.add(k,i,sh,data)
o.finish();assert os.stat(o.name).st_size*8<=2.5*o.n

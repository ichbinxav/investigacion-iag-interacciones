from select6 import *
if __name__=='__main__':
    m=Model(70,'a3')
    assert np.array_equal(np.argsort(m.mapping),order)
    tag='level3';wr=init(tag)
    k='gpt_neox.embed_in.weight'
    for i,sh,off,n in m.idx[k]:
        m.file.seek(off);wr.add(k,i,sh,m.file.read(n))
    cap=int(src.total*3/8)-wr.f.tell()-5000
    Y=m.hidden(C)
    Z,H,N=menu(Y,'level3')
    js,log=optimize(Z,H,N,cap)
    for (i,w),j in zip(grid(W),js):
        wr.add('embed_out.weight',i,w.shape,Path(f'bank/{i}-{j}').read_bytes())
    wr.finish()
    assert wr.n==src.total and 8*path(tag).stat().st_size<=3*wr.n
    json.dump(log,open(tag+'_bound.json','w'))
    evaluate(70,tag,'dev')
    from eval6 import run
    run(tag)

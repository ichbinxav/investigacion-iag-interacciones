from pack import *
from e8 import matrix,factor
from pathlib import Path
src=Model(70,'fp');base=Model(70,'safe')
freq=np.load('freq.npy')+1.5*(18000/(np.arange(50304)+2000))**1.25
order=np.argsort(-freq,kind='stable')
x=src.hidden(np.load('cal.npy')[:6])
u=np.load('70_dir.npy')
xp=x-(x@u.T)@u
def make(tag,bits,kind):
 o=Writer(70,tag)
 o.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 for k,arr in base.idx.items():
    if 'embed' in k:continue
    for i,sh,off,n in arr:base.file.seek(off);o.add(k,i,sh,base.file.read(n))
 cap=int(bits*src.total/8)-o.f.tell()-5000
 scores=[];wts=[]
 for end in (False,True):
    for j in range(0,len(order),1024):
        ids=order[j:j+1024]
        scores.append((freq[ids]**(.68 if end else .80)).mean()*(1.15 if end else 1))
        wts.append(len(ids)*512)
 def rates(k):
    return np.clip(.5*np.log2(scores)+k,1.14,5.5)
 a,b=-10,10
 for _ in range(55):
    mid=(a+b)/2
    if np.dot(wts,rates(mid))<=cap*8:a=mid
    else:b=mid
 limits=iter(rates(a));log=[]
 for end,k in enumerate(['gpt_neox.embed_in.weight','embed_out.weight']):
    m=np.memmap(src.path,offset=src.idx[k][0][2],dtype='<f2',mode='r',shape=(50304,512))
    plan=factor(xp,.12) if end and kind else None
    for i in range(0,len(order),1024):
        w=m[order[i:i+1024]].astype('f')
        rate=next(limits);n=int(w.size*rate/8)
        prefix=b''
        if end:
            p=w@u.T;w=w-p@u
            prefix=b'P'+frame(u.tobytes())+frame(p.tobytes())
        if rate<1.38:
            body=scalar(w,2)
            if len(body)+len(prefix)>n:body=b'Z'
        elif rate<1.85 and rate>1.76:body=scalar(w,3)
        else:body=b'E'+matrix(w,plan,n-len(prefix)-1)[0]
        if len(body)+len(prefix)>n:body=scalar(w,2)
        assert len(body)+len(prefix)<=n
        o.add(k,i,w.shape,prefix+body)
        log.append([k,i,rate,len(prefix+body),body[:1].decode()])
    del m
 o.finish();assert o.n==src.total and os.stat(o.name).st_size*8<=bits*o.n
 json.dump(log,open(tag+'.plan','w'))
 evaluate(70,tag,'dev')
if __name__=='__main__':
 for mode,bits,kind in [('a3',3,0),('b3',3,1),('b25',2.5,1)]:make(mode,bits,kind)

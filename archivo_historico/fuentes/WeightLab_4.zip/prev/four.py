from budget import *
from e8 import matrix,factor
num=70
src=Model(num,'fp');old=Model(num,'opt')
cal=np.load('cal.npy')[:6]
teacher={}
def save(k,w,x):teacher[k]=x.copy();return w
src.hidden(cal,save)
def build(mode,rate,blend):
 out=Writer(num,mode)
 for k,arr in old.idx.items():
    if 'embed' in k or len(arr[0][1])==1:
        for i,sh,o,n in arr:old.file.seek(o);out.add(k,i,sh,old.file.read(n))
 out.add('_order',0,[0],z(np.argsort(old.mapping).astype('<u2').tobytes()))
 def hook(k,_,x):
    w=src.weight(k)
    a=teacher[k]
    # rank-one ridge approximation of teacher/student mismatch
    plan=factor(x,.08)
    b=b'E'+matrix(w,plan,int(w.size*rate/8))[0]
    v=unpack(w.shape,b)
    if blend:
        r=a@w.T-x@v.T
        u=r.mean(0);u/=np.linalg.norm(u)+1e-10
        for j in range(3):
            u=r.T@(r@u);u/=np.linalg.norm(u)+1e-10
        t=x.T@(r@u);t/=np.linalg.norm(t)+1e-10
        h=x@t
        p=(h@r)/(h@h+1e-6)
        b=b'R'+frame(np.r_[p*blend,t].astype('<f2').tobytes())+b
    out.add(k,0,w.shape,b)
    return unpack(w.shape,b)
 old.hidden(cal,hook);out.finish()
 assert out.n==src.total and os.stat(out.name).st_size*8<=2.5*src.total
 evaluate(num,mode,'test')
for mode,rate,blend in [('v4a',3.67,0),('v4b',3.67,.65)]:build(mode,rate,blend)

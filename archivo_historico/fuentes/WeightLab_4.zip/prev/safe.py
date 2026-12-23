from pack import *
from e8 import matrix,factor
m=Model(70,'fp')
out=Writer(70,'safe')
def hook(k,w,x):
    payload=b'E'+matrix(w,factor(x,.08),int(w.size*3.90/8))[0]
    out.add(k,0,w.shape,payload)
    return w
m.hidden(np.load('cal.npy')[:6],hook)
for k,arr in m.idx.items():
 if 'embed' in k:
    for i,w in m.stream(k):
        payload=b'E'+matrix(w,None,int(w.size*3.90/8))[0]
        if 'out' in k:payload=projection(w,np.load('70_dir.npy'),lambda t:b'E'+matrix(t,None,int(t.size*3.90/8))[0])
        out.add(k,i,w.shape,payload)
 elif len(arr[0][1])==1:
    w=m.weight(k);out.add(k,0,w.shape,b'F'+w.astype('<f2').tobytes())
out.finish()
assert out.n==m.total and os.stat(out.name).st_size*2<=m.total
for ds in ['test','extra']:evaluate(70,'safe',ds)

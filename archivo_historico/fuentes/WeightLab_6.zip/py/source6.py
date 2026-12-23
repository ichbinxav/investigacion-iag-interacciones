from pack import *
from e8 import matrix,factor,recover
from sparse import sparse
from pathlib import Path
src=Model(70,'fp');base=Model(70,'safe')
freq=np.load('freq.npy');smooth=freq+1.5*(18000/(np.arange(50304)+2000))**1.25
order=np.argsort(-smooth,kind='stable')
v=len(order);dim=512
A,B=[np.vstack([w for i,w in src.stream(k)])[order] for k in ['gpt_neox.embed_in.weight','embed_out.weight']]
C=np.load('cal.npy')
def init(name,body='safe'):
 w=Writer(70,name);w.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 m=Model(70,body)
 for k,arr in m.idx.items():
    if 'embed' in k:continue
    for i,sh,off,n in arr:m.file.seek(off);w.add(k,i,sh,m.file.read(n))
 return w
def path(tag):
 return Path('70_'+tag+'.bin')
def grid(M,n=1024):
 for i in range(0,len(M),n):yield i,M[i:i+n]
def encode0(w,rate,plan=None):
 if rate<.9:return sparse(w,8)
 if rate<1.12:return scalar(w,2)
 return b'E'+matrix(w,plan,int(rate*w.size/8)-1)[0]
def inputmenu(g):
 # input prior with floor
 for i,w in grid(A):
    score=np.mean(smooth[order[i:i+len(w)]]**.95)
    rate=np.clip(.5*np.log2(score)+g,1.,5.4)
    yield i,w.shape,encode0(w,rate)
def applyin(writer,ins):
 for i,sh,b in ins:writer.add('gpt_neox.embed_in.weight',i,sh,b)
def onlyin(tag,ins,body='safe'):
 w=init(tag,body);applyin(w,ins)
 print(tag,'body+in',w.f.tell(),flush=True)
 w.finish()
 m=Model(70,tag);x=m.hidden(C)
 return x
if __name__=='__main__':
 print('teacher',flush=True)
 X=src.hidden(C);np.save('X.npy',X)
 for g in (1.24,1.49,1.71):
    ins=list(inputmenu(g))
    Y=onlyin('in'+str(g),ins)
    print(g,sum(len(b) for _,_,b in ins),np.mean((Y-X)**2),np.linalg.eigvalsh(X.T@X)[-5:],flush=True)
    np.save('Y'+str(g)+'.npy',Y)

from init import *
D=W.astype('d')
x=[]
for seq in np.load(iv/'fresh.npy'):
    for j in range(16):v=red.step(seq[j],j)
    x.append(v)
x=np.stack(x).astype('d')
d=np.array(u,'d'); d/=np.linalg.norm(d)
a=D@d
m=D.mean(0); m-=m@d*d
A=D-np.outer(a,d)-m;v=x-np.outer(x@d,d)
y=D@x.T;t=np.partition(y,-3,axis=0)[-3]
gap=t-m@x.T
r=np.linalg.norm(A,axis=1)
print(np.percentile(r,[0,10,50,90,100]),np.linalg.norm(m),np.percentile(gap-2.42*(x@d),[0,10,50,90,100]))
for z in [0,.5,1,1.25,1.5]:
 R=np.linalg.norm(A+(1-z)*m,axis=1)
 h=np.outer(a,x@d)+z*(m@x.T)+np.outer(R,np.linalg.norm(v,axis=1))
 print('ideal',z,(h<t).mean(),np.percentile(np.mean(h<t,axis=0),[0,25,50,90,100]))
 print('seed',z,(h<np.partition(y[:64],-3,axis=0)[-3]).mean())

from init import *
D=W.astype('d')
x=[]
for seq in np.load(iv/'fresh.npy')[:16]:
    for j in range(16):v=red.step(seq[j],j)
    x.append(v)
x=np.stack(x).astype('d')
print(np.percentile(mta,[0,1,25,50,90,99,100],axis=0))
d=np.array(u,'d'); d/=np.linalg.norm(d)
A=D-np.outer(D@d,d);v=x-np.outer(x@d,d)
print('var',np.linalg.norm(v,axis=1),np.linalg.norm(v.mean(0)), 'avg norm',np.linalg.norm(A,axis=1).mean())
a0=np.array(m.weight('gpt_neox.final_layer_norm.bias'),'d')
print(np.linalg.norm(a0),np.linalg.norm(v-(a0-(a0@d)*d),axis=1))
t=np.partition(D@x.T,-3,axis=0)[-3]
print('gaps', t-((D@d)[:,None]*(x@d)).max(axis=0),t-((D@d)[:,None]*(x@d)).mean(axis=0))
for mode in ['svd','var','raw']:
    if mode=='svd':B=np.linalg.eigh(A.T@A)[1][:,::-1]
    if mode=='var':B=np.eye(512)[:,np.argsort(np.linalg.norm(A,axis=0))[::-1]]
    if mode=='raw':B=np.eye(512)
    F=A@B;Z=v@B
    for p in (0,64,128,192,256,320,384,448):
        r=np.linalg.norm(F[:,p:],axis=1)
        up=D@x.T-F[:,p:]@Z[:,p:].T+np.outer(r,np.linalg.norm(Z[:,p:],axis=1))
        print(mode,p,np.mean(up<t),np.percentile(np.mean(up<t,axis=0),[0,50,100]))

from init import *
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4).astype('d')
u/=np.linalg.norm(u)
D=W.astype('d');m=D.mean(0);A=D-m-(D-m)@u[:,None]*u
B=np.linalg.eigh(A.T@A)[1][:,::-1];C=A@B
X=[]
for seq in np.load(iv/'fresh.npy'):
    for j in range(16):x=red.step(seq[j],j)
    X.append(x)
X=np.stack(X).astype('d');Y=(X-(X@u)[:,None]*u)@B
scores=D@X.T;floor=np.partition(scores,-3,axis=0)[-3]
base_scores=(D@u)[:,None]*(X@u)[None,:]+m@(X-(X@u)[:,None]*u).T
norms=np.sum(C*C,axis=1)
res={}
for typ in ['fixed','energy','weighted']:
    results=[]
    for p in (8,16,32,64,96,128,192,256,320,384):
        s=0;en=0
        for j,y in enumerate(Y):
            if typ=='fixed':order=np.arange(512)
            elif typ=='energy':order=np.argsort(-abs(y))
            else:order=np.argsort(-abs(y)*np.linalg.norm(C,axis=0))
            z=order[:p]
            y2=np.linalg.norm(y[order[p:]])
            upper=base_scores[:,j]+C[:,z]@y[z]+np.sqrt(np.maximum(0,norms-np.sum(C[:,z]**2,axis=1)))*y2
            s+=np.count_nonzero(upper<floor[j]);en+=1-y2*y2/(y@y)
        results.append([p,s/(len(D)*len(Y)),en/len(Y)])
    res[typ]=results;print(typ,results,flush=True)
(base/'diagnostico.json').write_text(json.dumps(res,indent=2))

from init import *
D=W.astype('d')
u=np.fromfile(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03'),dtype='<f4',count=512,offset=4).astype('d')
u/=np.linalg.norm(u)
a=D@u
m=D.mean(0)
R=D-m-(D-m)@u[:,None]*u
_,counts=np.unique(W,axis=0,return_counts=True)
print('duplicates',len(W)-len(counts),max(counts),'rank',np.linalg.matrix_rank(D-D[0]),flush=True)
X=[]
for seq in np.load(iv/'fresh.npy'):
    for j in range(16):x=red.step(seq[j],j)
    X.append(x)
X=np.stack(X).astype('d');Y=X-(X@u)[:,None]*u
scores=D@X.T
floor=np.partition(scores,-3,axis=0)[-3]
# Query-adaptive sparse coordinate accesses. Residual energy kept per row per slice.
for method in ['spectral']:
    if method=='spectral':
        U=np.linalg.eigh(R.T@R)[1][:,::-1];A=R@U;B=Y@U
    else:A=R;B=Y
    result=[]
    for p in (64,128,192,256,320,384):
        count=0
        for j,y in enumerate(B):
            if method=='mag':order=np.argsort(-abs(y))
            elif method=='variance':order=np.argsort(-abs(y)*np.linalg.norm(A,axis=0))
            else:order=np.arange(512)
            z=order[:p];tail=order[p:]
            up=m@X[j]+(a-m@u)*(X[j]@u)+A[:,z]@y[z]+np.linalg.norm(A[:,tail],axis=1)*np.linalg.norm(y[tail])
            count+=int(np.sum(up<floor[j]))
        result.append(count/(len(X)*len(W)))
    print(method,result,flush=True)

from cave import *
import pandas as pd
from scipy.linalg import qr
from scipy.stats import binomtest
files=[];G=[];M=[]
for line in Path('archivos.sha256').read_text().splitlines():
    digest,scene=line.split()
    if scene=='watercolors_ms.zip':continue
    fp=Path(sys.argv[1])/scene
    assert hashlib.sha256(fp.read_bytes()).hexdigest()==digest
    x=read_cube(fp).reshape(31,-1)
    g=np.zeros((31,31))
    for k in range(0,x.shape[1],8192):
        y=x[:,k:k+8192].astype(float)/65535
        g+=y@y.T
    G.append(g/x.shape[1]);M.append(x.mean(1)/65535);files.append(scene);print(scene,flush=True)
    del x
G=np.array(G);M=np.array(M)
I=np.eye(31);even=np.arange(0,31,2);odd=np.arange(1,31,2);rng=np.random.default_rng(52)
def residual(B,g):return np.sqrt(np.maximum(0,np.diag(B@g@B.T)))
def rank(sub):
    # receives Gram matrix of even indexed bands only
    D=np.diff(np.eye(16),axis=0)
    d=residual(D,sub)**2
    c=residual(np.diff(D,axis=0),sub)**2
    return d,np.r_[c,0]+np.r_[0,c]+d/4
def interp(ids):
    ids=np.sort(ids);Q=I.copy()
    for j in np.setdiff1d(np.arange(31),ids):
        p=np.searchsorted(ids,j);l,r=ids[p-1],ids[p]
        Q[j]=(I[l]*(r-j)+I[r]*(j-l))/(r-l)
    return Q
def fit(ids,prior):
    H=prior[np.ix_(ids,ids)]
    W=prior[:,ids]@np.linalg.inv(H+np.eye(len(ids))*np.trace(prior)*1e-5)
    Q=np.zeros_like(I);Q[:,ids]=W;Q[ids]=I[ids]
    return Q
def Aopt(P):
    S=P.copy();ids=[];eps=1e-5*np.trace(P)
    for _ in range(21):
        scores=(S*S).sum(0)/(S.diagonal()+eps)
        scores[ids]=-np.inf
        j=scores.argmax();ids.append(j)
        S-=np.outer(S[:,j],S[j])/(S[j,j]+eps)
    return np.array(ids)
out=[]
for i,scene in enumerate(files):
    def score(method,ids,Q,cal=0):
        assert np.all(Q[:,np.setdiff1d(np.arange(31),ids)]==0)
        e=residual(I-Q,G[i]);g=np.sqrt(np.mean(e**2))
        out.append([scene,method,len(ids),cal,g,e.max(),int(g>.01),int(e.max()>.01),' '.join(map(str,ids))])
    d,c=rank(G[i][np.ix_(even,even)])
    for name,z in [('diff',d),('curve',c)]:
        order=odd[np.argsort(-z)]
        for t in range(16):
            ids=np.r_[even,order[:t]]
            score(name,ids,interp(ids))
    ids=np.r_[even,odd[c>.01**2]]
    score('stop',ids,interp(ids))
    random=np.r_[even,rng.choice(odd,5,replace=False)]
    uniform=np.rint(np.linspace(0,30,21)).astype(int)
    for name,ids in [('LII',random),('uniform',uniform)]:score(name,ids,interp(ids))
    P=np.delete(G,i,axis=0).mean(0);mu=np.delete(M,i,axis=0).mean(0)
    for name,ids in [('ridge_LII',random),('ridge_uniform',uniform),('ridge_power',np.argsort(-P.diagonal())[:21]),('ridge_var',np.argsort(mu**2-P.diagonal())[:21]),('ridge_QR',qr(P,pivoting=True)[2][:21]),('ridge_A',Aopt(P))]:
        score(name,ids,fit(ids,P),28*31)
a=pd.DataFrame(out,columns='scene method count calibration rmse worst bad_global bad_band ids'.split());a.to_csv('results.csv',index=False)
b=a[(a['count']==21)|(a.method=='stop')]
print(b.groupby('method').agg(total=('count','sum'),rmse=('rmse','mean'),worst=('worst','mean'),bad=('bad_global','sum'),band=('bad_band','sum')))
for var in ['rmse','worst']:
    d=b.pivot(index='scene',columns='method',values=var)
    for method in ['uniform','LII']:
        z=d['diff']-d[method];nz=z[abs(z)>1e-10]
        print(var,method,'delta',z.mean(),'wins',sum(nz<0),'n',len(nz),'p adjusted',min(1,4*binomtest(sum(nz<0),len(nz)).pvalue))

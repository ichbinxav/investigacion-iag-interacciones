from cave import *
import pandas as pd
from scipy.linalg import qr
from scipy.stats import binomtest
PICS=[];files=[];G=[];M=[]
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
    PICS.append(x.max(1)/65535)
    del x
G=np.array(G);M=np.array(M)
np.savez("moments.npz",G=G,M=M,PICS=PICS,files=files)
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
for j,file in enumerate(files):
 P=np.delete(G,j,0).mean(0);Z=G[j];peak=PICS[j]
 ids=list(qr(P,pivoting=True)[2][:21]);Q=fit(ids,P)
 # rank using expected power of reconstruction from selected bands
 rank=np.argsort(-np.diag(Q@Z@Q.T))
 for name,order in [('descending',range(30,-1,-1)),('predpower',rank),('trainpeak',np.argsort(-(np.delete(PICS,j,0)>=.9).mean(0)))]:
    got=ids.copy()
    for i in order:
        if max(peak[got])>=.9:break
        if i not in got:got.append(i)
    assert (max(peak[got])>=.9)==(max(peak)>=.9)
    for label,L in [('QR',ids),(name,got)]:
        if label=='QR' and name!='descending':continue
        e=residual(I-fit(L,P),Z)
        out.append([file,label,len(L),np.sqrt(np.mean(e**2)),e.max(),e.max()>.01,max(peak)>=.9])
a=pd.DataFrame(out,columns='file method n rmse worst bad peak'.split());a.to_csv('cave.csv',index=False);print(a.groupby('method').agg({'n':'sum','rmse':'mean','bad':'sum','peak':'sum'}))
out=[]
for j,file in enumerate(files):
 P=np.delete(G,j,0).mean(0);Z=G[j];peak=PICS[j]
 ids=list(qr(P,pivoting=True)[2][:21])
 held=ids[-4:];base=ids[:-4]
 # prediction uses 17 bands, residual uses only held 4
 delta=residual(I-fit(base,P),Z)[held].max()
 stop=delta<=.01
 if not stop or max(peak[ids])<.9:ids=list(range(31))
 e=residual(I-fit(ids,P),Z)
 out.append([file,len(ids),delta,e.max(),e.max()>.01])
a=pd.DataFrame(out,columns='scene cost control worst bad'.split());a.to_csv('check.csv',index=False);print(a.cost.sum(),a.bad.sum())

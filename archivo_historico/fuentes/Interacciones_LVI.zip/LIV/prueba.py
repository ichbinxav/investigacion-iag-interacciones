from glasgow import *
from pathlib import Path
X,ref=load(sys.argv[1]);train=sorted(X)[::4];test=sorted(set(X)-set(train))
rows=[]
for j in range(12):
 ids=power([X[train[i]] for i in [j,j+12]])
 d=(56-abs(H[ids,1:].sum(0)).max())//2;assert d>=9
 for k in test:
    z=X[k];p=z[:,ids];stop=.1<ratio(p)<.5
    delta=max(rmse(recon(p,ids),ref)-rmse(recon(z,np.arange(256)),ref))
    rows.append([j,*k,d,delta,stop,stop and delta>0,4000*stop])
df=pd.DataFrame(rows,columns='j bg fl d delta stop bad gross'.split());df.to_csv('image.csv',index=False)
print(df.groupby('j')[['stop','bad','gross']].sum())
T=np.concatenate([X[k] for k in train])
med=np.median(T,0);mad=np.maximum(1,np.median(abs(T-med),0))
def score(x):return (abs(x-med)/mad).max((0,2))
Y=np.stack([score(X[k]) for k in train])
v=np.stack([X[k].mean(0) for k in train]);v[:,0]=0
order=np.argsort(-(v**2/(v**2).sum(1,keepdims=True)).mean((0,2)) )[:255]
assert set(order)==set(range(1,256))
rows=[]
for q in [.25,.5,.75]:
 t=np.quantile(Y[:,1:].max(1),q)
 live=Y>=t;seq=[]
 while live[:,order].any():
    h=order[np.argmax(live[:,order].sum(0))];seq.append(h);live=live[~live[:,h]]
 for name,ids in [('power',order),('cover',seq+[i for i in order if i not in seq]),('natural',range(1,256))]:
    for k in test:
        for i,h in enumerate(ids,1):
            yes=(abs(X[k][:,h]-med[h])/mad[h]).max()>=t
            if yes:break
        assert yes==(score(X[k])[1:].max()>=t)
        rows.append([q,t,name,*k,yes,i,20*i])
a=pd.DataFrame(rows,columns='q t method bg fl yes queries seconds'.split());a.to_csv('alarm.csv',index=False);print(a.groupby(['q','method'])[['yes','seconds']].sum())

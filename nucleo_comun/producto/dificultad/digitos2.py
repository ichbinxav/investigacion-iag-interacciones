import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression as LR
from scipy.stats import beta
X,y=load_digits(return_X_y=True); X=X/16; eps=.05
ks=[8,16,24,32,40,48]
cp=lambda k,n,d: 1. if k>=n else beta.ppf(1-d,k+1,n-k)
R=[]
for s in range(10):
    p=np.random.default_rng(s).permutation(len(y)); a,c,t=np.split(p,[len(p)//2,3*len(p)//4])
    orden=np.argsort(-X[a].var(0),kind='stable'); orac=1.
    ref=LR(max_iter=300).fit(X[a],y[a]); rc,rt=ref.predict(X[c]),ref.predict(X[t])
    # etapas anidadas; imitan a la referencia
    fijo=(1.,0.); casc=(1.,0.,0.,1.)
    ya=ref.predict(X[a]); rej=[(k,u) for k in ks for u in (.5,.7,.8,.9,.95,.98)]; mejor=2; d=.05
    for k in ks:
        o=orden[:k]; m=LR(max_iter=300).fit(X[a][:,o],ya)
        ec=(m.predict(X[c][:,o])!=rc); pc=m.predict_proba(X[c][:,o]).max(1)
        et=(m.predict(X[t][:,o])!=rt); pt=m.predict_proba(X[t][:,o]).max(1)
        if orac==1. and et.mean()<=eps: orac=k/64
        if fijo[0]==1. and cp(ec.sum(),len(c),d/len(ks))<=eps: fijo=(k/64,et.mean())
        for u in (.5,.7,.8,.9,.95,.98):
            q=pc>=u
            if cp((ec&q).sum(),len(c),d/len(rej))<=eps:
                co=k/64+(1-k/64)*(1-q.mean())
                if co<mejor:
                    mejor=co; z=pt>=u; casc=(k/64+(1-k/64)*(1-z.mean()),(et&z).mean(),z.mean(),k/64)
    R.append((*casc,*fijo,orac)); print(s,np.round(R[-1],3),flush=True)
R=np.array(R); print("media coste cascada %.3f error %.3f A %.3f c %.3f | fijo coste %.3f error %.3f | fijo con ventaja %.3f"%tuple(R.mean(0)))
print("repartos con cascada<=0.5:",(R[:,0]<=.5).sum()," gana al fijo:",(R[:,0]<R[:,4]).sum()," error<=5%:",(R[:,1]<=.05).sum())
print("gana al fijo con ventaja:",(R[:,0]<R[:,6]).sum())

from optical_lib import *
import pandas as pd
def get(k):return np.stack([data[k][i] for i in range(1,11)])
X={k:get(k) for k in train+test}
def errors(k,ii):
 return np.array([loss(measure(X[k][:,:,c],ii)[1]) for c in range(2)])
full={k:errors(k,np.arange(256)) for k in X}
def assess(k,ii):
 a=X[k][:,ii[ii!=0]]
 r=(a.var(0,ddof=1).sum(0)/10/(np.sum(a.mean(0)**2,0)+1e-10)).min()
 return r,max(errors(k,ii)-full[k])
out=[]
for j,cal in enumerate([train]+[[train[i],train[i+12]] for i in range(12)]):
 S=np.stack([X[k].mean(0) for k in cal]);S[:,0]=0
 P=(S**2/np.sum(S**2,axis=1,keepdims=True)).mean((0,2))
 ids=optimize(P,56)[0];power=np.argsort(-P)[:56]
 for method,ii in [('cert',ids),('power',power)]:
    cut=max([r for r,d in [assess(k,ii) for k in cal] if d>0]+[-1])
    for k in test:
        r,d=assess(k,ii)
        out.append([j,len(cal),str(cal),method,dist(ii),*k,r,cut,d,int(r>cut),int(r>cut and d>0),int(d<=0)])
a=pd.DataFrame(out,columns='fold n calibration method distance bg fl ratio cut worst_delta stop failure oracle'.split())
a.to_csv('LI_results.csv',index=False)
b=a.groupby(['fold','method','n','distance'])[['stop','failure','oracle']].sum().reset_index()
b['hours']=(4000*b.stop-5120*b.n)/3600
print(b.to_string(index=False));b.to_csv('LI_summary.csv',index=False)
for j,g in a.query("method=='cert'").groupby('fold'):
 print('max stops with zero degradation using this threshold family',j,(g.ratio>g.ratio[g.worst_delta>0].max()).sum())

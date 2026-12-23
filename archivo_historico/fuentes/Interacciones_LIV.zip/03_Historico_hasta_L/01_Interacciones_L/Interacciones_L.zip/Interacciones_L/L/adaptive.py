from optical_lib import *
import pandas as pd
def get(key,ch):return np.stack([data[key][i][:,ch] for i in range(1,11)])
def assess(ii,key):
    u=[];v=[];ratio=[]
    for ch in [0,1]:
        a=get(key,ch)
        p=a[:,ii];p=p[:,ii!=0]
        ratio.append(np.sum(p.var(0,ddof=1))/10/(np.sum(p.mean(0)**2)+1e-10))
        u.append(loss(measure(a,ii)[1]));v.append(loss(measure(a,np.arange(256))[1]))
    return min(ratio),np.max(np.subtract(u,v)),u,v
with open('adaptive.csv','w') as f:
 w=csv.writer(f);w.writerow(['m','method','bg','fl','threshold','ratio','stop','oracle','reads','rmse0','rmse1','full0','full1'])
 S=np.stack([np.stack([get(k,c).mean(0) for k in train]) for c in [0,1]])
 S[:,:,0]=0;P=(S**2/np.sum(S**2,axis=2,keepdims=True)).mean((0,1));order=np.argsort(-P)
 for m in [42,56]:
    for method,ii in [('cert',np.loadtxt('joint%d.txt'%m,dtype=int)),('power',order[:m]),('cake',cake[:m])]:
        cal=[assess(ii,k) for k in train]
        cut=max([r for r,d,_,_ in cal if d>0]+[-1])
        for key in test:
            r,d,u,v=assess(ii,key)
            stop=r>cut
            w.writerow([m,method,*key,cut,r,int(stop),int(d<=0),20*(m if stop else 256),*(u if stop else v),*v])
a=pd.read_csv('adaptive.csv')
a['miss']=a.stop*(1-a.oracle)
a['time_net_hours']=(5120-a.reads)/3600
print(a.groupby(['m','method'])[['stop','miss','oracle','time_net_hours']].sum())
print(a.groupby(['m','method'])[['rmse0','rmse1','full0','full1']].mean())

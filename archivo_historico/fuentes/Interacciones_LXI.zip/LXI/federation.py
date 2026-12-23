"""Simulated reliable metadata, single untrusted response per partition, trusted replacement."""
import numpy as np,pandas as pd,csv,time
from sklearn.datasets import load_wine,load_digits,load_diabetes
def bounds(n,u,v,f):
 # u: untrusted, v: trusted. Only queried uncertain partitions appear.
 lo=sum(v.values())+sum(u.values())-sum(sorted(u.values(),reverse=True)[:f])
 hi=sum(v.values())+sum(u.values())+sum(x for i,x in enumerate(n) if i not in u and i not in v)+sum(sorted((n[i]-x for i,x in u.items()),reverse=True)[:f])
 return lo,hi
def run(n,c,answers,k,f,method,truth):
 u={};v={};cost=0;actions=[]
 a=list(range(len(n)))
 if method in ['cheap','all']:a.sort(key=lambda i:c[i])
 if method=='ratio':a.sort(key=lambda i:c[i]/n[i])
 while True:
    lo,hi=bounds(n,u,v,f)
    if (method!='all' or not a) and (lo>=k or hi<k):break
    if a:
        if method=='optimistic':
            # long-term potential of a query weighted by the closer threshold
            rate=(1+sum(u.values()))/(2+sum(n[i] for i in u))
            i=max(a,key=lambda i:(min(n[i]*rate,k-lo)+min(n[i]*(1-rate),hi-k+1))/c[i])
        else:i=a[0]
        u[i]=answers[i];cost+=c[i];a.remove(i);actions.append((i,1))
    else:
        def score(i):
            z=u.pop(i);v[i]=z;l,h=bounds(n,u,v,f);del v[i];u[i]=z
            return ((l-lo+hi-h)/c[i],-c[i])
        i=max(list(u),key=score)
        z=u.pop(i);v[i]=truth[i];f-=int(z!=v[i]);assert f>=0
        cost+=3*c[i];actions.append((i,3))
 return lo>=k,cost,len(actions),len(v),lo,hi
def trial():
 rng=np.random.default_rng(60)
 with open('federation.csv','w') as dest:
    w=csv.writer(dest);w.writerow('data feature cut quota f attack method answer wrong cost calls trusted lower upper micros'.split())
    for name,get in [('Wine',load_wine),('Digits',load_digits),('Diabetes',load_diabetes)]:
        X=get().data
        groups=np.array_split(rng.permutation(len(X)),16)
        costs=rng.integers(1,11,16)
        for col in range(min(10,X.shape[1])):
            vals=[X[p,col] for p in groups]
            for pct in (.3,.7):
                cut=np.quantile(X[:,col],pct)
                # The adapter separates its private responses from accessible metadata
                L=[i for i,x in enumerate(vals) if min(x)<cut<=max(x)]
                known=sum(len(x) for x in vals if min(x)>=cut)
                n=[len(vals[i]) for i in L];c=[int(costs[i]) for i in L]
                z=[int(sum(vals[i]>=cut)) for i in L]
                for pctk in (.05,.2,.3,.5,.7,.8,.95):
                    k=int(np.ceil(pctk*len(X)))-known
                    for f in (0,1,2):
                        for attack in ('flip','target'):
                            y=z.copy()
                            for i in sorted(range(len(n)),key=lambda i:c[i])[:f]:
                                y[i]=n[i]-z[i] if attack=='flip' else (0 if sum(z)>=k else n[i])
                            for method in ('all','fixed','cheap','ratio','optimistic'):
                                t=time.perf_counter_ns()
                                ans,cost,calls,trust,l,h=run(n,c,y,k,f,method,z)
                                us=(time.perf_counter_ns()-t)/1000
                                assert l<=sum(z)<=h and ans==(sum(z)>=k)
                                w.writerow([name,col,pct,pctk,f,attack,method,int(ans),int(ans!=(sum(z)>=k)),cost,calls,trust,l+known,h+known,us])
if __name__=='__main__':
 trial()
 d=pd.read_csv('federation.csv')
 print(d.groupby(['f','method'])[['wrong','cost','calls','trusted','micros']].sum())
 print(d.groupby('method').cost.sum())

from prior import *
import csv,time,itertools,sys
def sample(seed):
 r=np.random.default_rng(seed)
 x=np.zeros(256);x[r.choice(256,15,replace=False)]=r.uniform(80,120,15)*r.choice([-1,1],15)
 return x
def risk(m,t):return sum(comb(m,j)*6**j for j in range(5+t))/7**m
def tryone(x,seed,mode,k,t,g,method):
 r=np.random.default_rng(seed)
 noise=r.uniform(-1,1,k);idx=r.choice(k,4,replace=False)
 false=r.uniform(-100,100,k)
 start=time.perf_counter()
 def read(w,i):
    if i in idx and mode in [0,3]:return 1000 if mode==0 else false[i]
    return w@x+noise[i]
 if method in ('tree','erase'):v,pre=proposal(read,r,groups=g,budget=k)
 else:
    A=r.integers(0,7,(k,256))/6;y=np.array([read(w,i) for i,w in enumerate(A)])
    good=abs(y)<980;A=A[good];y=y[good]
    A=A-A.mean(0);y=y-y.mean()
    w=np.zeros(256)
    def top(z,n):return np.argsort(abs(z))[-n:]
    def refit(s):
      z=np.zeros(256);z[s]=np.linalg.lstsq(A[:,s],y,rcond=None)[0];return z
    if method=='OMP':
      ids=[]
      for _ in range(15):
        d=abs(A.T@(y-A@w))/np.maximum(np.linalg.norm(A,axis=0),1e-10)
        d[ids]=-1;ids.append(np.argmax(d));w=refit(ids)
    if method=='CoSaMP':
      for _ in range(12):
        s=np.union1d(np.flatnonzero(w),top(A.T@(y-A@w),30))
        z=refit(s);w=refit(top(z,15))
    if method=='IHT':
      eta=.95/np.linalg.norm(A,2)**2
      for _ in range(100):
        z=w+eta*A.T@(y-A@w);w[:]=0;ii=top(z,15);w[ii]=z[ii]
    if method=='Lasso':w=Lasso(alpha=.1,max_iter=3000,tol=.001).fit(A,y).coef_
    if method=='LP':
      a=np.column_stack([A,-A]);q=linprog(np.ones(512),A_ub=np.vstack([a,-a]),b_ub=np.r_[y+2,2-y]);w=q.x[:256]-q.x[256:] if q.success else w
    v=refit(top(w,15));v=np.sign(v)*np.clip(abs(v),80,120)
 m=56-k
 B=r.integers(0,4 if method=="erase" else 7,(m,256))/6
 z=B@x+r.uniform(-1,1,m)
 if mode==1:
    ii=np.argsort(abs(z-B@v))[-4:];z[ii]=(B@v)[ii]
 if mode==2:z[r.choice(m,4,replace=False)]=1000
 err=abs(z-B@v)
 ok=sum(err>5.6)<=t
 if method=="erase":ok=sum(abs(z)>901)<=4 and (err[abs(z)<=901]<=5.6).all()
 fp=sum((v!=0)&(x==0));fn=sum((v==0)&(x!=0));match=fp+fn==0
 return [method,mode,k,t,g,seed,int(ok),int(match),int(ok and match),int(ok and not match),int(ok)*fp,int(ok)*fn,max(abs(x-v)),np.linalg.norm(x-v)/np.sqrt(15),(sum(comb(m,j)*3**j for j in range(5))/4**m if method=="erase" else risk(m,t)),time.perf_counter()-start]
def run(name,base,n,configs):
 with open(name+'.csv','w') as f:
    w=csv.writer(f);w.writerow('method mode k t groups seed accepted correct_raw good bad fp fn linf norm15 risk seconds'.split())
    for method,k,t,g in configs:
      for mode in range(4):
        rows=[tryone(sample([base,i,mode]),base*100000+i*10+mode,mode,k,t,g,method) for i in range(n)]
        w.writerows(rows);f.flush()
        print(method,k,t,g,mode,sum(x[8] for x in rows),sum(x[9] for x in rows),flush=True)
if __name__=='__main__':
 if sys.argv[1]=="extra":run("extra",5302,300,[("erase",43,0,19)])
 if sys.argv[1]=="erase":run("erase",5301,300,[("erase",43,0,19)])
 if sys.argv[1]=='dev':
    run('dev',5300,80,[('tree',k,t,g) for k,t in [(45,0),(43,2),(40,4)] for g in [17,19,21]])
 if sys.argv[1]=='test':
    run('test',5301,300,[('tree',47,0,19),('tree',45,0,19),('tree',40,4,19),('tree',43,2,19)])
 if sys.argv[1]=='compare':
    from scipy.optimize import linprog
    from sklearn.linear_model import Lasso
    run('compare',5301,60,[(m,40,4,0) for m in ['OMP','CoSaMP','IHT','Lasso','LP']])

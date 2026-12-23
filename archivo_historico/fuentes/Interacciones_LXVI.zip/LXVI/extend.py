exec(open('experiment.py').read().split('out=[]')[0])
rng=np.random.default_rng(6603);rows=[];cases=[]
for r in range(30):
 j=rng.permutation(len(Y));y=Y[j];c=slice(300,1300);test=slice(1300,None)
 def fit(k):
  x=V[k][j];return LogisticRegression(C=1,max_iter=500).fit(x[:300],y[:300]).decision_function(x)
 f=fit('full');z=fit('zero');base=(f>0)==y
 B=K[:,j[:300]][j];mu=f[:300].mean()
 p=mu+B@solve(B[:300]+np.eye(300),f[:300]-mu,assume_a='pos')
 for name,m in [('direct',z),('ridge',p),('agree',np.where(z*p>0,np.sign(p)*np.minimum(abs(p),abs(z)),0)),('mean',(z+p)/2)]:
  scores=abs(m)*(base&((m>0)!=y));n=1000
  for alpha in [.001,.005,.01]:
   rank=int(np.ceil((n+1)*(1-alpha)));tau=np.sort(scores[c])[rank-1];retry=abs(m)<=tau
   ok=(np.where(retry,f,m)>0)==y;lost=base&~ok;gain=~base&ok
   nr=retry[test].sum();token=21*700+117*nr
   def cost(n,prefix,disc):return n*(1+prefix)-disc*max(0,n-1)*prefix
   saving=1-token/(700*117)
   cached=1-(cost(700,20,.9)+cost(nr,116,.9))/cost(700,116,.9)
   rows.append([r,name,alpha,tau,base[test].sum(),ok[test].sum(),lost[test].sum(),gain[test].sum(),nr,saving,cached,int(saving>.5 and lost[test].sum()==0)])
   if name=='ridge' and alpha==.001:
    cases.extend(zip([r]*700,j[test],y[test],f[test],m[test],retry[test],lost[test]))
 print(r,flush=True)
d=pd.DataFrame(rows,columns='split model alpha threshold base correct lost won retry saving cached success'.split());d.to_csv('extend.csv',index=False)
pd.DataFrame(cases,columns='split id label full predicted retry lost'.split()).to_csv('cases.csv',index=False)
print(d.groupby(['model','alpha']).agg({'base':'mean','correct':'mean','lost':['mean','max'],'saving':['mean','min','max'],'cached':'mean','success':'sum'}).to_string())

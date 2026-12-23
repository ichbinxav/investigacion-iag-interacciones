exec(open('ejecutar.py').read().split('for f,')[0])
out=[];rng=np.random.default_rng(42)
for f,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=21).split(Y)):
 for h in range(3):
  A=X[h,tr];Z=(A-A.mean(0))/A.std(0);W=(X[h,te]-A.mean(0))/A.std(0);th=np.quantile(Z,.9,axis=0)
  ix=np.linspace(0,699,8,dtype=int);T=Z[:,ix];H=la.solve(T.T@T+.01*np.eye(8),T.T)
  err=abs((Z-T@H@Z)/(1-np.diag(T@H))[:,None]).max(0)
  for noise in [0,.01,.05,.1]:
   hat=(W[:,ix]+rng.uniform(-noise,noise,(len(te),8)))@H@Z
   for factor in [1,2,4,8]:
    ask=abs(hat-th)<=err*factor+noise*abs(H@Z).sum(0);ask[:,ix]=True
    w=np.where(ask,W,hat)>=th;z=W>=th
    out.append([noise,factor,ask.sum(),(z&~w).sum(),(~z&w).sum()])
d=pd.DataFrame(out,columns='ruido factor canales FN FP'.split()).groupby(['ruido','factor']).sum();print(d);d.to_csv('acotado.csv')

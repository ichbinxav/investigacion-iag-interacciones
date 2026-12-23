exec(open('ejecutar.py').read().split('for f,')[0])
out=[]
for f,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=21).split(Y)):
 for h in range(3):
  A=X[h,tr];Z=(A-A.mean(0))/A.std(0);W=(X[h,te]-A.mean(0))/A.std(0);threshold=np.quantile(Z,.9,axis=0)
  V=la.svd(Z,full_matrices=False)[2]
  for k in [8,16,32,48]:
   for method,ix in [('uniforme',np.linspace(0,699,k,dtype=int)),('QR',la.qr(V[:k],pivoting=True,mode='economic')[2][:k])]:
    T=Z[:,ix];U=W[:,ix];H=la.solve(T.T@T+.01*np.eye(k),T.T)
    hat=U@H@Z
    err=abs((Z-T@H@Z)/(1-np.diag(T@H))[:,None]).max(0)
    for factor in [1,2,4,8,16]:
     ask=abs(hat-threshold)<=err*factor;ask[:,ix]=True
     w=np.where(ask,W,hat)>=threshold;z=W>=threshold
     for i,l in enumerate(te):
      out.append([method,k,factor,h,l,ask[i].sum(),(ask[i].sum()>k),sum(z[i]&~w[i]),sum(~z[i]&w[i])])
r=pd.DataFrame(out,columns='metodo k factor equipo muestra canales segunda FN FP'.split());r.to_csv('guardia.csv',index=False)
d=r.groupby(['metodo','k','factor']).sum(numeric_only=True).reset_index().sort_values('canales')
print(d.query('FN==0 and FP==0').head(12).to_string(index=False));print(d.head(3))

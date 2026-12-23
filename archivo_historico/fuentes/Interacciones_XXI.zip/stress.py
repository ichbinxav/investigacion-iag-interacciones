exec(open('ejecutar.py').read().split('for f,')[0])
out=[]
for f,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=2026).split(Y)):
 for h in range(3):
  A=X[h,tr];Z=(A-A.mean(0))/A.std(0);W=(X[h,te]-A.mean(0))/A.std(0)
  for k in [8,700]:
   ix=np.linspace(0,699,k,dtype=int);T=Z[:,ix];U=W[:,ix]
   for target,B,C in [('canales',Z,W),('composicion',Y[tr]-Y[tr].mean(0),Y[te]-Y[tr].mean(0))]:
    if target=='canales' and k==700:continue
    for reg in ([.01] if target=='canales' else [.01,1]):
     H=T.T@la.inv(T@T.T+reg*np.eye(len(T)));hat=U@H@B
     err=abs((B-T@H@B)/(1-np.diag(T@H))[:,None]).max(0)
     for factor in [1,2,4]:
      for q in ([.5,.75,.9,.95] if target=='canales' else [.8]):
       th=np.quantile(B,q,axis=0);ask=abs(hat-th)<=err*factor
       if target=='canales':ask[:,ix]=True
       w=np.where(ask,C,hat)>=th;z=C>=th
       out.append([target,k,reg,factor,q,ask.sum(),(ask.sum(1)>(k if target=='canales' else 0)).sum(),z.sum(),(z&~w).sum(),(~z&w).sum()])
d=pd.DataFrame(out,columns='objetivo k reg factor q comprobaciones muestras_extra positivos FN FP'.split()).groupby(['objetivo','k','reg','factor','q']).sum()
print(d.to_string());d.to_csv('stress.csv')

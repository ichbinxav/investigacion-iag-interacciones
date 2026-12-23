import pandas as pd,numpy as np
x=pd.read_csv('test_results.csv')
a=x.pivot(index='name',columns='method',values='rmse')
b=x.pivot(index='name',columns='method',values='sam')
print(a.shape)
for m in a.columns:
 print(m,round(a[m].mean(),4),round(b[m].mean(),5),round(100*(1-a.cnn128.mean()/a[m].mean()),2),int((a.cnn128<=a[m]).sum()),int((b.cnn128<=b[m]).sum()),int(((a.cnn128<=a[m])&(b.cnn128<=b[m])).sum()))
for label,t in a.groupby(a.index.str.split('/').str[0]):
 print(label,len(t),float(1-t.cnn128.mean()/t.mean256.mean()),int((t.cnn128<=t.mean256).sum()))
for arm in ['cnn128','total128']:
 for ref in ['mean256','cubic256','detail256','cnn256']:
    ok=(a[arm]<=a[ref])&(b[arm]<=b[ref])
    print(arm,ref,'RMSE wins',int((a[arm]<=a[ref]).sum()),'both',int(ok.sum()),'mean reduction',round(100*(1-a[arm].mean()/a[ref].mean()),2),'angle reduction',round(100*(1-b[arm].mean()/b[ref].mean()),2))

import pandas as pd,numpy as np,zipfile
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import average_precision_score,roc_auc_score
f=zipfile.ZipFile('secom.zip');a=np.loadtxt(f.open('secom.data'))
b=pd.read_csv(f.open('secom_labels.data'),sep=' ',header=None)
idx=pd.to_datetime(b[1],dayfirst=True).argsort().values
x=a[idx];y=b[0].to_numpy()[idx]==1
split=int(.7*len(x));med=np.nanmedian(x[:split],axis=0);x=np.nan_to_num(np.where(np.isnan(x),med,x))
ids=np.arange(590)
for k in (590,295,60):
 model=ExtraTreesClassifier(n_estimators=300,class_weight='balanced',random_state=46,n_jobs=2).fit(x[:split,ids[:k]],y[:split])
 if k==590:ids=np.argsort(-model.feature_importances_)
 s=model.predict_proba(x[split:,np.arange(590) if k==590 else ids[:k]])[:,1]
 z=y[split:];hits=np.argsort(-s)[:47]
 print(k,len(s),sum(z),roc_auc_score(z,s),average_precision_score(z,s),sum(z[hits]))

from tokenizers import Tokenizer
import numpy as np,json,pandas as pd,collections
from scipy.special import logsumexp
exec(open('vocab.py').read().split("for j in range(19):")[0])
t=Tokenizer.from_file('q63tok').compile()
ids=[i for i in range(152064) if t.decode([i]).strip() in ['+','-']]
print('variants',ids)
sign=np.array([t.decode([i]).strip()=='+' for i in ids])
W=np.vstack([read(j)[[i%8192 for i in ids if i//8192==j]] for j in sorted(set(i//8192 for i in ids))])
L=(x@W.T).reshape(3,2000,-1);np.savez('symbol_scores.npz',ids=ids,L=L,sign=sign)
raw=np.load('unrestricted.npz')['idx'];p=pd.read_csv('probe_predictions.csv')
z={'gold':p.gold.values}
for j,k in enumerate(['full','short','zero']):
 z[k+'_normalized']=np.array([{'+':1,'-':0}.get(t.decode([int(i)]).strip(),-1) for i in raw[j]])
 z[k+'_max']=sign[L[j].argmax(1)].astype(int)
 z[k+'_sum']=(logsumexp(L[j][:,sign],axis=1)>logsumexp(L[j][:,~sign],axis=1)).astype(int)
df=pd.DataFrame(z);df.to_csv('variant_predictions.csv',index=False)
a=df.iloc[400:];base=a.full_normalized==a.gold
for k in a.columns[1:]:
 c=a[k]==a.gold;print(k,c.sum(),int((~base&c).sum()),int((base&~c).sum()),'invalid',int((a[k]<0).sum()))

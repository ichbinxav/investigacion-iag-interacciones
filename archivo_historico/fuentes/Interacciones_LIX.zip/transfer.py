from joint import model,quant
import csv,numpy as np,pandas as pd
src=open('transformer.py').read().split("p,ops=forward")[0]
with open('transfer.csv','w') as f:
 out=csv.writer(f);out.writerow(['seed','bits','method','accuracy','loss'])
 for seed in range(60,65):
    exec(src.replace('default_rng(59)',f'default_rng({seed})'))
    for bits in (2,3,4,8):
     for method in ('near','sum','joint'):
        T=[quant(w,None,bits,method) if i!=1 else w for i,w in enumerate(P)]
        p,_=model(T,X[1400:])
        out.writerow([seed,bits,method,np.mean(p.argmax(1)==y[1400:]),-np.log(p[np.arange(len(p)),y[1400:]]).mean()])
    f.flush()
print(pd.read_csv('transfer.csv').groupby(['bits','method']).mean())

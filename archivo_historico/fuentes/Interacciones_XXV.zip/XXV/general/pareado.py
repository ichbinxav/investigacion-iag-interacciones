from universal import np,pd
for fname in ['adaptive','stress']:
 r=pd.read_csv(fname+'.csv')
 b=pd.read_csv('control/'+fname+'.csv')
 assert (b[r.columns.drop('q',errors='ignore')]==r[r.columns.drop('q',errors='ignore')]).all().all()
 print('identico',fname,len(b))
df=pd.concat([pd.read_csv(x+'.csv') for x in ['general','results','adaptive','optimized']])
co=df[df.dataset.str.startswith('corn')].copy()
assert not co.duplicated(['dataset','sample','method']).any()
z=co.groupby(['method','sample']).reads.mean().unstack()
out=[]
for method,x in z.iterrows():
 diff=(z.loc['todos_4']-x).values
 r=np.random.default_rng(2026)
 boot=r.choice(diff,size=(10000,len(diff))).mean(1)
 out.append([method,x.mean(),diff.mean(),*np.percentile(boot,[2.5,97.5]),sum(diff<0),sum(diff==0),sum(diff>0)])
g=pd.DataFrame(out,columns=['metodo','media','diferencia','p025','p975','gana','empata','pierde'])
print(g.to_string(index=False));g.to_csv('pareado.csv',index=False)
print(co[co.method=='todos_4'].groupby('dataset').reads.agg(['mean','median','sum','max']))

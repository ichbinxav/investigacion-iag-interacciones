import pandas as pd,numpy as np,zipfile,itertools as it
from sklearn.ensemble import RandomForestClassifier
from functools import lru_cache
a=pd.read_csv(zipfile.ZipFile('water.zip').open('water-treatment.data'),header=None,na_values='?')
a.index=pd.to_datetime(a[0].str[2:],format='%d/%m/%y')
a=a.sort_index().dropna(subset=[23,24,25,26])
v=a[[23,24,25,26]].values
b=np.column_stack([(v[:,0]<6.5)|(v[:,0]>8.5),v[:,1]>25,v[:,2]>100,v[:,3]>35])
j=int(.65*len(b));tr=b[:j];te=b[j:]
states=np.array(list(it.product([0,1],repeat=4)))
def codes(z):return z@np.array([8,4,2,1])
m=RandomForestClassifier(n_estimators=200,min_samples_leaf=10,random_state=18).fit(a.iloc[:j][[1,3,9,10,15,16,22]],codes(tr))
P=np.zeros((len(te),16));P[:,m.classes_]=m.predict_proba(a.iloc[j:][[1,3,9,10,15,16,22]])
prior=np.bincount(codes(tr),minlength=16)+.5;prior=prior/prior.sum()
res=[];logs=[]
for city,price in [('Urbandale',[5,20,20,10]),('Clinton',[15,25,25,15])]:
 c=np.array(price)
 for k in [1,2,3,4]:
  def ordercost(z,order):
   w=z[:,order];s=w.cumsum(1);done=(s>=k)|(np.arange(1,5)-s>4-k)
   return c[list(order)].cumsum()[done.argmax(1)]
  orders=list(it.permutations(range(4)));best=min(orders,key=lambda o:ordercost(tr,o).sum())
  def tree(p):
   @lru_cache(None)
   def dp(indices,rem):
    y=states[list(indices)].sum(1)>=k
    if y.all() or not y.any():return (0,-1,int(y[0]))
    def cost(i):
     d=c[i]
     for u in (0,1):
      child=tuple(h for h in indices if states[h,i]==u)
      d+=p[list(child)].sum()/p[list(indices)].sum()*dp(child,tuple(t for t in rem if t!=i))[0]
     return d
    return min((cost(i),i,-1) for i in rem)
   def run(x):
    ids=tuple(range(16));rem=tuple(range(4));paid=0
    while True:
     _,i,r=dp(ids,rem)
     if i<0:return paid,r
     paid+=c[i];ids=tuple(h for h in ids if states[h,i]==x[i]);rem=tuple(t for t in rem if t!=i)
   return run
  y=te.sum(1)>=k
  # even a clairvoyant certificate must establish k positives or 5-k negatives
  floor=np.array([sum(sorted(c[row==r])[:k if r else 5-k]) for row,r in zip(te,y)])
  base=tree(prior);dyn=[tree(.95*p+.05*prior)(z) for p,z in zip(P,te)]
  std=[base(z) for z in te]
  assert np.array_equal(np.array(dyn)[:,1],y) and np.array_equal(np.array(std)[:,1],y)
  vals={'completo':np.full(len(y),c.sum()),'barato':ordercost(te,tuple(c.argsort())),'mejor_fijo_train':ordercost(te,best),'arbol':np.array(std)[:,0],'XVIII':np.array(dyn)[:,0],'cota':floor}
  assert all((z>=floor).all() for z in vals.values())
  ref=min(vals[t].sum() for t in ['barato','mejor_fijo_train','arbol'])
  res.append([city,k,j,len(y),y.sum(),*[z.sum() for z in vals.values()],1-vals['XVIII'].sum()/ref,1-floor.sum()/ref])
  for i,date in enumerate(a.index[j:]):logs.append([city,k,date,y[i],dyn[i][1],*[z[i] for z in vals.values()]])
d=pd.DataFrame(res,columns=['tarifa','k','train','test','alertas',*vals,'ahorro','techo']);print(d.to_string(index=False));d.to_csv('agua.csv',index=False)
pd.DataFrame(logs,columns=['tarifa','k','fecha','real','pred',*vals]).to_csv('auditoria.csv',index=False)

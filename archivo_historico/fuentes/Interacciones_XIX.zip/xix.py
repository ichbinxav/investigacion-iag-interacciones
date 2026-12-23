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
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
aux=a[[1,3,9,10,15,16,22]].values
pred=[]
for i in [1,2]:
 model=ExtraTreesClassifier(n_estimators=150,random_state=19,min_samples_leaf=4).fit(aux[:j],tr[:,i])
 pred.append(model.predict_proba(aux[j:])[:,1])
tree=DecisionTreeClassifier(min_samples_leaf=20,max_depth=4,random_state=19).fit(aux[:j],tr.any(1))
leaf=tree.apply(aux);safe=np.array([not tr[leaf[:j]==l].any() for l in leaf[j:]])
# historical transfer: fit first half, use before/after split for independent performance of rule
early=np.bincount(codes(tr[:j//2]),minlength=16)+.5
orders=list(it.permutations(range(4)))
def cost(rows,o,k):
 z=rows[:,o].cumsum(1);return c[list(o)].cumsum()[((z>=k)|(np.arange(1,5)-z>4-k)).argmax(1)]
def best(rows,k):return min(orders,key=lambda o:cost(rows,o,k).sum())
logs=[];summary=[]
for city,price in [('Urbandale',[5,20,20,10]),('Clinton',[15,25,25,15])]:
 c=np.array(price);y=te.any(1);ref=pd.read_csv('agua.csv').query('tarifa==@city and k==1').iloc[0]
 B=min(ref.barato,ref.mejor_fijo_train,ref.arbol,ref.XVIII)
 def save(method,z,out=None):
  if out is None:out=z<c.sum()
  if method=='2_paralelo':out=out|te[:,1]
  elif method=='fijo':out=out|te[:,o[-1]]
  elif method=='4_transferencia':out=out|te[:,best(tr[:j//2],1)[-1]]
  elif method.startswith('1_3_6'):out=out|te[np.arange(len(y)),np.array(orders)[ranks,-1]]
  fn=(y&~out).sum();fp=(out&~y).sum()
  summary.append([city,method,z.sum(),fn,fp,B,100*(1-z.sum()/B)])
  for d,t,h,r in zip(a.index[j:],y,out,z):logs.append([city,method,d,int(t),int(h),r])
 o=best(tr,1);z=cost(te,o,1)
 save('fijo',z)
 save('4_transferencia',cost(te,best(tr[:j//2],1),1))
 # simultaneous pH and solids, then oxygen demand tests
 save('2_paralelo',c[0]+c[3]+(~te[:,[0,3]].any(1))*(c[2]+(~te[:,2])*c[1]))
 for p in [.05,.2,.5]:
  ask=(np.array(pred).T>=p);ask=ask&~te[:,[0,3]].any(1)[:,None]
  save('3_sustituir_'+str(p),c[0]+c[3]+ask@c[[1,2]],te[:,[0,3]].any(1)|(ask&te[:,1:3]).any(1))
 save('6_hoja_sin_alertas',z*(~safe),((z<c.sum())|te[:,o[-1]])&~safe)
 # learn ranking on full joint distribution, including unseen patterns
 for alpha in [0,.5,1]:
  probs=P*alpha+(1-alpha)*prior
  ranks=np.stack([probs@cost(states,o,1) for o in orders],axis=1).argmin(1)
  paid=np.stack([cost(te,o,1) for o in orders],axis=1)[np.arange(len(y)),ranks]
  save('1_3_6_certificado_'+str(alpha),paid)
 # additional objective: report k=1,2,3 simultaneously
 sep=sum(cost(te,best(tr,k),k) for k in [1,2,3])
 def share(rows,o):
  s=rows[:,o].cumsum(1)
  return c[list(o)].cumsum()[np.where(s[:,2]==3,2,3)]
 so=min(orders,key=lambda o:share(tr,o).sum())
 shared=share(te,so)
 assert np.array_equal(np.minimum(te[:,so].sum(1),3),np.where(te[:,so][:,:3].all(1),3,te.sum(1)))
 print(city,'1 separate, shared, panel',sep.sum(),shared.sum(),len(te)*c.sum())
pd.DataFrame(logs,columns='tarifa metodo fecha real salida USD'.split()).to_csv('auditoria.csv',index=False)
d=pd.DataFrame(summary,columns='tarifa metodo USD FN FP referencia ahorro_pct'.split());print(d.to_string(index=False));d.to_csv('resultados.csv',index=False)
a=pd.read_csv('baumgartner2019_reaction_data.csv');p=pd.read_csv('baumgartner2019_compound_info.csv').set_index('name')['price (CHF)'].to_dict()
cat=['Precatalyst','N-H nucleophile ','Base','Make-Up Solvent ID']
def packages(g):
 return sum(p[x] for x in set(g[cat].values.ravel()))
u=a.replace({'Triethylamine':'TEA','tBuBrettPhos (Preliminary)':'tBuBrettPhos'})
separate=sum(packages(g) for _,g in u.groupby(cat[1]));shared=packages(u)
print('5 separate, shared, reduction',separate,shared,1-shared/separate)
print('all',len(a),sum(a['Reaction Yield']>=70))

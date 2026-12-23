from motor import *
from minimo import solve
from zipfile import ZipFile
def tasks():
 for name,X in datasets():
  for f,Z,C,T,ids,_,_ in folds(X):yield name,f,Z,C,T,ids
 for name in ['Coffee','Meat','Beef']:
  with ZipFile('../raw/'+name.lower()+'.zip') as z:
   a,b=[np.loadtxt(z.open(name+'_'+t+'.txt'))[:,1:] for t in ['TRAIN','TEST']]
  nc=19 if len(a)>=50 else 9
  ix=np.random.default_rng(25).permutation(len(a));train=a[ix[nc:]];mu=train.mean(0);sd=train.std(0)
  yield name,0,(train-mu)/sd,(a[ix[:nc]]-mu)/sd,(b-mu)/sd,np.arange(len(b))
def run():
 rows=[];choices=[];costs=[]
 for name,f,Z,C,T,ids in tasks():
  (v,kind,design,a),opts=select(Z)
  print(name,f,kind,design,a,v,flush=True)
  for val,k,b,anchors in opts:costs.append([name,f,k,b,len(anchors),val])
  g=Modelo(Z,C,a,kind);choices.append([name,f,kind,design,' '.join(map(str,a)),v,g.q])
  for i,x in zip(ids,T):
   truth=x>=g.th
   for m in ['auto','gain','audit']:
    pred,c,status,abst=g.inspect(x.__getitem__,policy=m,audit=int(m=='audit'),rng=np.random.default_rng(26000+i))
    opt=-1
    if m=='auto':
     s=solve(g,x)
     if s is not None:
      opt=len(a)+len(s)
      assert len(c)>=opt and np.array_equal(pred,truth)
    rows.append([name,f,i,m,len(x),len(c),sum(truth&~pred),sum(pred&~truth),status,opt])
  pd.DataFrame(rows,columns='base fold sample metodo n lecturas FN FP estado minimo'.split()).to_csv('resultados.csv',index=False)
  pd.DataFrame(choices,columns='base fold clase diseno anclas estimacion q'.split()).to_csv('modelos.csv',index=False)
 pd.DataFrame(costs,columns='base fold clase diseno anclas estimacion'.split()).to_csv('candidatos.csv',index=False)
if __name__=='__main__':run()

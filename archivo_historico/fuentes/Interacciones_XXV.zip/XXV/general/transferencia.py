"""Fixed protocol for four external sets and blocks of electrical measurements."""
from universal import *
from zipfile import ZipFile
from control.benchmark import gaussian_path,evaluate_states,qlevel
def data():
 for name in ['Coffee','Meat','Beef']:
  with ZipFile('../raw/'+name.lower()+'.zip') as z:
   a,b=[np.loadtxt(z.open(name+'_'+t+'.txt'))[:,1:] for t in ['TRAIN','TEST']]
  nc=19 if len(a)>=50 else 9
  ix=np.random.default_rng(25).permutation(len(a))
  yield name,a[ix[nc:]],a[ix[:nc]],b
 # 120 consecutive complete entries per block. Fixed steps in chronological order.
 x=np.load('../../XXIV/electricidad.npz' if os.path.exists('../../XXIV/electricidad.npz') else '../../x24/electricidad.npz')['x']
 starts=np.linspace(0,len(x)-120,440,dtype=int)
 X=np.array([x[i:i+120] for i in starts])
 yield 'potencia',X[:160],X[160:200],X[200:]
def run():
 rows=[]
 for name,a,b,c in data():
  mu=a.mean(0);sd=a.std(0);sd[sd<1e-12]=1
  Z,C,T=[(mat-mu)/sd for mat in [a,b,c]]
  n=Z.shape[1];ix=np.linspace(0,n-1,4,dtype=int)
  g=Graph(Z,C,4,False)
  Q=Z.T@Z/(len(Z)-1)+1e-4*np.eye(n)
  alpha=max(.05,1/(len(b)+1))
  q=qlevel([max(s[3] for s in gaussian_path(x,Q,g.th,ix,'integrated_variance',12)) for x in C],alpha)
  for i,t in enumerate(T):
   seen={}
   def read(j):
    if j not in seen:seen[j]=t[j]
    return seen[j]
   w,_=g.inspect(read);y=t>=g.th
   rows.append([name,i,n,'todos_4',len(seen),sum(y&~w),sum(w&~y)])
   r,fn,fp=evaluate_states(gaussian_path(t,Q,g.th,ix,'integrated_variance',12),q,t,g.th)
   rows.append([name,i,n,'varianza_integrada_4',r,fn,fp])
  print(name,len(rows),flush=True)
 f=pd.DataFrame(rows,columns='base fila n metodo consultas FN FP'.split())
 f.to_csv('transferencia.csv',index=False)
 print(f.groupby(['base','metodo'])[['n','consultas','FN','FP']].sum())
if __name__=='__main__':run()

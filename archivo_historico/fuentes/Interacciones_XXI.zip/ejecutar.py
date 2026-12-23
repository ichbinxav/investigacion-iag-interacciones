import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,scipy.io as io,scipy.linalg as la
from sklearn.cross_decomposition import PLSRegression
from sklearn.linear_model import Ridge,orthogonal_mp
from sklearn.model_selection import KFold
d=io.loadmat('corn.mat',simplify_cells=True)
X=np.stack([d[i+'spec']['data'] for i in ['m5','mp5','mp6']]);Y=d['propvals']['data']
names=['humedad','aceite','proteina','almidon'];rows=[];bands=[];audit=[]
def snv(x):return (x-x.mean(1,keepdims=True))/x.std(1,keepdims=True)
for f,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=21).split(Y)):
 a=X[0,tr];y=Y[tr];th=np.quantile(y,.8,axis=0);u=y.mean(0);sd=y.std(0)
 for h in range(3):
  b=X[h,te];t=Y[te]
  def record(m,k,p):
   assert p.shape==t.shape
   for i,n in enumerate(names):
    z=t[:,i]>=th[i];w=p[:,i]>=th[i]
    rows.append([m,k,h,f,n,len(t),z.sum(),sum(z&~w),sum(~z&w),sum(abs(p[:,i]-t[:,i]))])
   for ix,l in enumerate(te):audit.append([m,k,h,f,l,*p[ix],*t[ix],*th])
  def pls(m,A,B,k):
   record(m,k,PLSRegression(n_components=min(8,k),scale=True).fit(A,y).predict(B))
  pls('PLS',a,b,700)
  pls('5_SNV',snv(a),snv(b),700)
  record('ridge',700,Ridge(alpha=1e-4).fit(a,y).predict(b))
  # Paired reference calibration uses only training samples on each instrument
  A=X[h,tr]; mu=A.mean(0);s=A.std(0);Z=(A-mu)/s;W=(b-mu)/s
  pls('PLS_local',A,b,700)
  _,_,V=la.svd(Z,full_matrices=False)
  idx=la.qr(V[:48],pivoting=True,mode='economic')[2]
  # greedy joint residual reduction
  R=(y-u)/sd;D=Z.copy();order=[]
  for step in range(48):
   score=((D.T@R)**2).sum(1)/(np.square(D).sum(0)+1e-6);score[order]=-1
   j=int(score.argmax());order.append(j);v=D[:,j]/np.linalg.norm(D[:,j]);R-=np.outer(v,v@R);D-=np.outer(v,v@D)
  for k in [8,16,32,48]:
   uniform=np.linspace(0,699,k,dtype=int)
   for label,ix in [('uniforme',uniform),('2_QR',idx[:k]),('6_inverso',order[:k])]:
    pls(label,A[:,ix],b[:,ix],k)
   groups=np.array_split(np.arange(700),k)
   avg=lambda x:np.stack([x[:,g].mean(1) for g in groups],axis=1)
   pls('1_bandas',avg(A),avg(b),k)
   H=la.hadamard(1024)[1:k+1,:700].T/np.sqrt(700)
   pls('3_multiplex',Z@H,W@H,k)
   M=V[:32,uniform].T;norm=np.linalg.norm(M,axis=0)
   coeff=orthogonal_mp(M/norm,W[:,uniform].T,n_nonzero_coefs=min(6,k-1)).T/norm
   rec=coeff@V[:32]
   pls('4_dispersa',Z,rec,k)
   for label,ix in [('uniforme',uniform),('QR',idx[:k]),('inverso',order[:k])]:
    fit=Ridge(alpha=.01).fit(Z[:,ix],Z)
    hat=fit.predict(W[:,ix]);hat[:,ix]=W[:,ix]
    z=W>=np.quantile(Z,.9,axis=0);w=hat>=np.quantile(Z,.9,axis=0)
    bands.append([label,k,h,f,z.size,z.sum(),(z&~w).sum(),(~z&w).sum(),np.sum(np.all(z==w,axis=1))])
r=pd.DataFrame(rows,columns='metodo k equipo fold propiedad n positivos FN FP error_abs'.split());r.to_csv('resultados.csv',index=False)
pd.DataFrame(audit,columns=['metodo','k','equipo','fold','muestra']+[p+n for p in ['estimado_','real_','umbral_'] for n in names]).to_csv('auditoria.csv.gz',index=False)
q=pd.DataFrame(bands,columns='metodo k equipo fold n positivos FN FP exactos'.split());q.to_csv('canales.csv',index=False)
print(r.groupby(['metodo','k'])[['positivos','FN','FP']].sum().to_string())
print(q.groupby(['metodo','k'])[['n','positivos','FN','FP','exactos']].sum().to_string())

"""Interacciones XXV. No labels beyond the acquired channels are passed to policies."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,scipy.io as io,scipy.linalg as la
from sklearn.model_selection import KFold
A=np.linspace(0,699,8,dtype=int);pool=np.setdiff1d(np.arange(700),A)
def kmin(errors):
 i=np.flatnonzero(errors)
 return int(i[-1]+1-len(i)) if len(i) else -1
def order(hat,th,E):
 return pool[np.argsort(abs(hat[pool]-th[pool])/np.maximum(E[pool],1e-14),kind='stable')]
def fit(train):
 mu=train.mean(0);sd=train.std(0)
 Z=(train-mu)/sd;th=np.quantile(Z,.9,axis=0)
 T=Z[:,A];H=la.solve(T.T@T+.01*np.eye(len(A)),T.T)
 B=H@Z
 R=(Z-T@B)/(1-np.diag(T@H))[:,None]
 R[:,A]=0
 E=np.max(abs(R),axis=0)
 L=np.max(abs(np.diff(R,axis=1)),axis=0)
 k=[]
 for r,z in zip(R,Z):
  pred=z-r
  k.append(kmin(((z>=th)!=(pred>=th))[order(pred,th,E)]))
 return mu,sd,th,B,E,L,max(k)
def envelope(E,L):
 # Exact distance closure of pointwise and slope limits along the spectral chain.
 s=np.r_[0,np.cumsum(L)]
 amp=np.minimum(np.minimum.accumulate(E-s)+s,np.minimum.accumulate((E+s)[::-1])[::-1]-s)
 amp=np.maximum(amp,0);amp[A]=0
 return amp,s
def choose(policy,ids,lo,hi,s,t,rank,k):
 l=lo[ids];u=hi[ids];center=(l+u)/2
 if policy=='cercania':return ids[np.argmin(abs(t[ids]-center)/np.maximum(u-l,1e-15))]
 if policy=='amplitud':return ids[np.argmax(u-l)]
 if policy=='mitad':
  splits=np.split(ids,np.flatnonzero(np.diff(ids)>1)+1)
  group=max(splits,key=len)
  return group[len(group)//2]
 if policy=='orden_k':return ids[np.argmin(rank[ids])]
 # Limit candidate count, never the number of predictions checked.
 ix=np.unique(np.linspace(0,len(ids)-1,min(len(ids),36),dtype=int))
 cand=ids[ix];dist=abs(s[cand,None]-s[ids])
 z=np.clip(np.zeros(len(ids)),l,u)
 gain=np.zeros(len(ix))
 for values,weight in [(z,.50),(l*.5+center*.5,.25),(u*.5+center*.5,.25)]:
  v=values[ix,None]
  resolves=((v-dist>=t[ids])|(v+dist<t[ids]))
  w=1.0 if policy=='ganancia' else 1.+(rank[ids]>k)*.25
  gain+=weight*(resolves*w).sum(1)
 return cand[np.argmax(gain)]
def active(policy,probe,hat,t,amp,s,seq,k):
 lo=-amp.copy();hi=amp.copy()
 rank=np.full(len(hat),-1);rank[seq]=np.arange(len(seq))
 while True:
  ids=np.flatnonzero((lo<t)&(hi>=t))
  if not len(ids):return lo>=t,False
  j=choose(policy,ids,lo,hi,s,t,rank,k)
  v=probe(j)-hat[j]
  if v<lo[j]-1e-10 or v>hi[j]+1e-10:
   return np.array([probe(i) for i in range(len(hat))])>=hat+t,True
  dist=abs(s-s[j]);lo=np.maximum(lo,v-dist);hi=np.minimum(hi,v+dist)
  lo[j]=hi[j]=v
def run(seed=21):
 d=io.loadmat('corn.mat',simplify_cells=True)
 samples=np.stack([d[i+'spec']['data'] for i in ['m5','mp5','mp6']])
 out=[]
 for fold,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=seed).split(np.arange(80))):
  for h,X in enumerate(samples):
   mu,sd,th,B,E,L,k=fit(X[tr])
   for l in te:
    w=(X[l]-mu)/sd
    for fac in (1,1.5,2,4):
     amp,s=envelope(E*fac,L*fac)
     for pol in ['XXI','cercania','amplitud','mitad','orden_k','ganancia','XXV']+(['solo_k'] if fac==1 else []):
      obs={}
      def read(j):
       if j not in obs:obs[j]=w[j]
       return obs[j]
      anchor=np.array([read(i) for i in A])
      hat=anchor@B;hat[A]=anchor
      t=th-hat;seq=order(hat,th,E)
      pred=(hat>=th);abort=False
      if pol=='XXI':
       for j in np.flatnonzero(abs(t)<=E*fac):pred[j]=read(j)>=th[j]
      elif pol=='solo_k':
       correct=0
       for j in seq:
        if correct>k:break
        b=read(j)>=th[j];correct+=int(b==pred[j]);pred[j]=b
      else:pred,abort=active(pol,read,hat,t,amp,s,seq,k)
      # Evaluation only. Check both false negatives and false positives.
      true=w>=th;r=w-hat
      compatible=np.all(abs(r)<=E*fac+1e-10) and np.all(abs(np.diff(r))<=L*fac+1e-10)
      real=kmin((true!=(hat>=th))[seq]);estimated=kmin((pred!=(hat>=th))[seq])
      fn=int((true&~pred).sum());fp=int((~true&pred).sum())
      if compatible and pol!='solo_k':assert fn+fp==0
      out.append([seed,fold,h,l,pol,fac,len(obs),fn,fp,int(abort),int(compatible),k,real,estimated,int(real>k),int(estimated>k),int(true.sum()),int((true!=(hat>=th)).sum())])
  print('pliegue',seed,fold,len(out),flush=True)
 f=pd.DataFrame(out,columns='semilla pliegue equipo muestra metodo factor canales FN FP completo compatible k_aprendido k_real k_estimado fallo alarma positivos errores_iniciales'.split())
 f.to_csv(f'espectros_{seed}.csv',index=False)
 f['detectado']=f.fallo*f.alarma;f['k_correcto']=(f.k_real==f.k_estimado).astype(int)
 g=f.groupby(['metodo','factor'])['canales FN FP completo compatible fallo detectado alarma k_correcto positivos errores_iniciales'.split()].sum().reset_index()
 g.to_csv(f'comparacion_{seed}.csv',index=False)
 if seed==21:
  prev=pd.read_csv('xxi_original.csv').query("metodo=='uniforme' and k==8 and factor in [1,2,4]")
  keys=['equipo','muestra','factor']
  a=f.query("metodo=='XXI' and factor in [1,2,4]").merge(prev,on=keys)
  assert len(a)==720
  for col in ['canales','FN','FP']:assert (a[col+'_x']==a[col+'_y']).all()
 print(g[g.factor==1].to_string(index=False),flush=True)
if __name__=='__main__':
 for seed in [21,2026]:run(seed)

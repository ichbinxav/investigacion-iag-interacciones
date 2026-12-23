import numpy as np,csv
x=np.load('potencia.npy').astype(np.int64)
def run(w,H,mode):
 # Separate ingestion stage: construct exact summaries, then access only summaries and requested samples.
 f=np.pad(x,(0,(-len(x))%w),constant_values=-1).reshape(-1,w)
 n=(f>=0).sum(1);S=f.clip(0).sum(1);Q=(f.clip(0)**2).sum(1);mx=f.max(1)
 y=np.zeros_like(f,dtype=bool); queries=groups=0;left=0
 for b in range(len(n)):
  m,s,q=int(n[b]),int(S[b]),int(Q[b]);p=0
  if not m:continue
  if mode=='max' and mx[b]<H:continue
  cap=0
  if mode=='mom':
   for k in range(min(m,s//H),0,-1):
    if s<m*H and (q-k*H*H)*(m-k)<(s-k*H)**2:continue
    if q>(k-1)*H**2+(s-(k-1)*H)**2:continue
    cap=k;break
   left+=cap
  while m:
   if mode!='max' and s<H:break
   if mode=='mom':
    D=(m-1)*(m*q-s*s);u=m*H-s
    if u>0 and u*u>D:break
    if u<=0 and u*u>=D:
     y[b,p:]=f[b,p:]>=0;break
   if not p: groups+=1
   while f[b,p]<0:p+=1
   z=int(f[b,p]);queries+=1;y[b,p]=(z>=H);s-=z;q-=z*z;m-=1;p+=1
  if mode=='mom':assert y[b].sum()<=cap
 truth=f>=H
 assert np.array_equal(y,truth)
 return [w,H,mode,int(n.sum()),int(truth.sum()),int((n>0).sum()),groups,queries,round(100*queries/n.sum(),5),left if mode=='mom' else '']
if __name__=='__main__':
 with open('picos.csv','w') as g:
  w=csv.writer(g);w.writerow('block threshold method valid positives blocks opened readings pct cap'.split())
  for b in (5,15,60):
   for t in (7000,8000,9000,10000):
    for method in ('sum','mom','max'):
     r=run(b,t,method);w.writerow(r);g.flush()
     if b==15:print(r,flush=True)


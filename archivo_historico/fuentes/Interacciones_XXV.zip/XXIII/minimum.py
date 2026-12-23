from adaptive import *
def mandatory(y,B):
 # count conflicts after a one-point perturbation in O(sum(dim)) per alternative
 s=[(int(sum(y[a]<y[b])),int(sum(y[a]>y[b]))) for _,_,_,a,b in P]
 total=sum(u>0 and v>0 for u,v in s)
 opt=np.full(N,100)
 for x,row in enumerate(grid):
  for val in range(4):
   if val==y[x]:continue
   n=total
   for k,(i,u,v,a,b) in enumerate(P):
    if row[i] not in [u,v]:continue
    q=x+(u-row[i])*int(np.prod(dims[i+1:]));t=x+(v-row[i])*int(np.prod(dims[i+1:]))
    m,l=s[k];n-=int(m>0 and l>0)
    r=val if q==x else y[q];w=val if t==x else y[t]
    m+=int(r<w)-int(y[q]<y[t]);l+=int(r>w)-int(y[q]>y[t])
    n+=int(m>0 and l>0)
   opt[x]=min(opt[x],n)
 return opt<=B
if __name__=='__main__':
 y=read()
 for B in [1,2]:
  mask=mandatory(y,B);obs=np.where(mask,y,-1);lo,hi=bounds(obs,B)
  print(B,mask.sum(),len(evidence(obs)[0]),evidence(obs)[1],(lo!=hi).sum())
  while (lo!=hi).any():
   i=np.flatnonzero(lo!=hi)[0];obs[i]=y[i];lo,hi=bounds(obs,B)
  print(B,'upper',sum(obs>=0))
  np.savetxt(f'certificado{B}.csv',np.c_[np.flatnonzero(obs>=0),obs[obs>=0],mask[obs>=0]],fmt='%d',delimiter=',',header='id,etiqueta,obligatoria',comments='')

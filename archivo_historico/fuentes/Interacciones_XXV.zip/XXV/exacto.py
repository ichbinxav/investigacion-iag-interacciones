"""Possible rank-error budget under current intervals. Uses only queried values."""
import espectro as es
from limites import exact_min
from espectro import np,pd
from calibrado import sets
def rank_bounds(lo,hi,t,s,seq):
 l=lo[seq];u=hi[seq];a=t[seq];x=s[seq];negative=a>0
 forced_err=np.where(negative,l>=a,u<a)
 forced_ok=np.where(negative,u<a,l>=a)
 lower=int(max(np.cumsum(forced_ok)[forced_err],default=-1))
 count=np.cumsum(~forced_err)-(~forced_err).astype(int)
 best=-1
 for j in np.flatnonzero(~forced_ok)[::-1]:
  if count[j]<=best:break
  if forced_err[j]:best=max(best,int(count[j]));continue
  dist=abs(x[:j]-x[j])
  if negative[j]:more=negative[:j]&(a[:j]<=a[j]-dist)
  else:more=~negative[:j]&(a[:j]>=a[j]+dist)
  best=max(best,int(count[j]-(more&~forced_err[:j]).sum()))
 return lower,best
def classify(lo,hi,t,s,seq,k):
 lower,upper=rank_bounds(lo,hi,t,s,seq)
 if lower>k:return 'invalido'
 if upper<=k:return 'valido'
 return 'pendiente'
def run():
 rows=[]
 for name,sensor,f,tr,te,ids in sets():
  n=tr.shape[1];es.A=np.linspace(0,n-1,8,dtype=int);A=es.A;es.pool=np.setdiff1d(np.arange(n),A)
  nc=19 if len(tr)>=50 else 9
  ix=np.random.default_rng(25+f).permutation(len(tr))
  train=tr[ix[nc:]];cal=tr[ix[:nc]]
  mu,sd,th,B,E,L,_=es.fit(train)
  E=np.maximum(E,1e-10);E[A]=0;L=np.maximum(L,1e-10)
  def score(r):
   return max((abs(r[es.pool])/E[es.pool]).max(),(abs(np.diff(r))/L).max())
  scores=[];ks=[]
  for w in (cal-mu)/sd:
   hat=w[A]@B;hat[A]=w[A]
   seq=es.order(hat,th,E)
   scores.append(score(w-hat));ks.append(es.kmin(((w>=th)!=(hat>=th))[seq]))
  scale=max(scores);k=max(ks);amp,s=es.envelope(E*scale,L*scale)
  for idx,w in zip(ids,(te-mu)/sd):
   hat=w[A]@B;hat[A]=w[A];t=th-hat;seq=es.order(hat,th,E)
   lo=-amp.copy();hi=amp.copy();asked=8;abort=False
   rank=np.full(len(hat),-1);rank[seq]=np.arange(len(seq))
   history=[];earliest=None;start=rank_bounds(lo,hi,t,s,seq)
   while True:
    if earliest is None:
     history.append((asked,lo.copy(),hi.copy()))
     status=classify(lo,hi,t,s,seq,k)
     if status!='pendiente':earliest=(asked,status)
    uncertain=np.flatnonzero((lo<t)&(hi>=t))
    if not len(uncertain):break
    j=es.choose('cercania',uncertain,lo,hi,s,t,rank,k)
    v=w[j]-hat[j];asked+=1
    if v<lo[j]-1e-10 or v>hi[j]+1e-10:
     asked=n;abort=True;lo=hi=w-hat
     if earliest is None:earliest=(asked,classify(lo,hi,t,s,seq,k))
     break
    dist=abs(s-s[j]);lo=np.maximum(lo,v-dist);hi=np.minimum(hi,v+dist)
    lo[j]=hi[j]=v
   if earliest[1]=='invalido' and not abort:
    left=-1;right=len(history)-1
    while right-left>1:
     mid=(left+right)//2;_,l0,h0=history[mid]
     if exact_min(l0,h0,t,s,seq)>k:right=mid
     else:left=mid
    earliest=(history[right][0],'invalido')
   real=es.kmin(((w>=th)!=(hat>=th))[seq])
   good=score(w-hat)<=scale+1e-10
   exact=rank_bounds(lo,hi,t,s,seq)
   correct=((real>k)==(earliest[1]=='invalido'))
   if good:assert correct and exact==(real,real) and start[0]<=real<=start[1]
   rows.append([name,sensor,f,idx,n,k,real,int(good),start[0],start[1],*earliest,asked,int(abort),int(correct),int(earliest[0]<asked)])
 df=pd.DataFrame(rows,columns='base equipo pliegue muestra n k real compatible inferior superior primera decision consultas completo correcto anticipado'.split())
 df.to_csv('deteccion_exacta.csv',index=False)
 print(df.groupby('base')[['primera','consultas','compatible','completo','correcto','anticipado']].sum())
 print(df[df.k<df.real][['base','k','real','primera','decision','consultas','compatible']])
if __name__=='__main__':run()

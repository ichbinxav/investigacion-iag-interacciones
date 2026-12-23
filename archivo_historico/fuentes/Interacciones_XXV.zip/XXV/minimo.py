import espectro as es
from espectro import np,pd
from calibrado import sets
def optimal(t,r,amp,s):
 intervals=[]
 for j in np.flatnonzero((-amp<t)&(amp>=t)):
  d=abs(s-s[j])
  ok=(r-d>=t[j]) if r[j]>=t[j] else (r+d<t[j])
  ids=np.flatnonzero(ok)
  assert ok[j] and len(ids)==ids[-1]-ids[0]+1
  intervals.append((ids[-1],ids[0],j))
 hit=[];witness=[]
 for end,start,j in sorted(intervals):
  if not hit or hit[-1]<start:
   hit.append(end);witness.append(j)
 lo=-amp.copy();hi=amp.copy()
 for j in hit:
  d=abs(s-s[j]);lo=np.maximum(lo,r[j]-d);hi=np.minimum(hi,r[j]+d)
 assert not ((lo<t)&(hi>=t)).any()
 assert np.array_equal(lo>=t,r>=t)
 return hit,witness
def main():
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
  def resid(w):
   hat=w[A]@B;hat[A]=w[A]
   return th-hat,w-hat
  scale=max(score(resid(w)[1]) for w in (cal-mu)/sd)
  amp,s=es.envelope(E*scale,L*scale)
  for idx,w in zip(ids,(te-mu)/sd):
   t,r=resid(w)
   if score(r)>scale:continue
   hit,proof=optimal(t,r,amp,s)
   rows.append([name,sensor,f,idx,8+len(hit),' '.join(map(str,hit)),' '.join(map(str,proof))])
 g=pd.DataFrame(rows,columns='base equipo pliegue muestra minimo indices testigos'.split())
 g.to_csv('certificados.csv',index=False)
 print(g.groupby('base').minimo.agg(['size','sum']))
if __name__=='__main__':main()

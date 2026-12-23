exec(open('real.py').read().split('rows=[]')[0])
for nm in ['m5spec','mp5spec','mp6spec']:
 x=d[nm]['data'];X=np.floor(16*(x-x[tr].mean(0))/x[tr].std(0))
 def pairs(idx):
  i,j=np.triu_indices(len(idx),1);i,j=idx[i],idx[j];v=(Y[i]!=Y[j]).any(1);i,j=i[v],j[v]
  m=X[i]==X[j];print(nm,len(idx),'unicos',sum(~m.any(0)))
  assert m.any(0).all()
  bad=np.zeros((700,700),bool)
  for a in m:
   ids=np.flatnonzero(a);bad[np.ix_(ids,ids)]=1
  return np.triu(~bad,k=1)
 p=pairs(tr);q=pairs(np.arange(80));assert not (q&~p).any()
 hit=np.zeros_like(p)
 for i in te:
  for j in tr:
   ids=np.flatnonzero(X[i]==X[j]);hit[np.ix_(ids,ids)]=1
 print('pares 60, pares 80, pares 60 con al menos una coincidencia en reserva',p.sum(),q.sum(),(hit&p).sum(),'imprescindibles 80',np.flatnonzero((q.sum(0)+q.sum(1))==q.sum()))

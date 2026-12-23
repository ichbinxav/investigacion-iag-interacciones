import pandas as pd,numpy as np,zipfile
a=pd.read_csv(zipfile.ZipFile('water.zip').open('water-treatment.data'),header=None,na_values='?')
a.index=pd.to_datetime(a[0].str[2:],format='%d/%m/%y')
a=a.sort_index().dropna(subset=[23,24,25,26])
v=a[[23,24,25,26]].values[316:]
Y=np.column_stack([(v[:,0]<6.5)|(v[:,0]>8.5),v[:,1]>25,v[:,2]>100,v[:,3]>35])
assert Y.shape==(171,4)
rows=[]
for policy in ['optimo','reciente','panel']:
 M=np.full(Y.shape,policy=='panel')
 for k in range(4):
  for t in range(7,172):
   ix=np.arange(t-1,t-8,-1)
   if (M[ix,k]&Y[ix,k]).any():continue
   if policy=='optimo' and Y[ix,k].any():M[ix[Y[ix,k]][0],k]=True
   else:
    for j in ix:
     M[j,k]=True
     if Y[j,k]:break
 n=pos=0
 for w in [7,14,30,60]:
  for t in range(w,172):
   for mask in range(1,16):
    cols=[j for j in range(4) if (mask>>j)&1]
    sub=Y[t-w:t,cols];seen=M[t-w:t,cols]
    assert (seen&sub).any() or (seen.all() and not sub.any())
    n+=1;pos+=sub.any()
 rows.append([policy,n,pos,M.sum(),M.sum(0)@[5,20,20,10],Y.sum(),(Y&~M).sum()])
df=pd.DataFrame(rows,columns='metodo decisiones alertas lecturas USD eventos sin_medir'.split())
df.to_csv('ventanas.csv',index=False);print(df.to_string(index=False))

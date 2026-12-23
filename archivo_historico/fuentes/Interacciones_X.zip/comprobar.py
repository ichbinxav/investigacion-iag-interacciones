"""Lightweight independent replay of the tree and recorded predictions, no network."""
import numpy as np,csv
from plan import inspect
from varias import risk
z=np.load('ordenes.npz')
def replay(y,B):
 answer=np.full(y.size,-1);q=r=0
 stack=[(0,len(y),int(y.sum()))];q+=1
 while stack:
  i,j,k=stack.pop();n=j-i
  if k==0 or k==n:answer[i:j]=int(k==n)
  elif n>B:
   m=(i+j)//2;j1=int(y[i:m].sum());q+=1
   stack.extend([(i,m,j1),(m,j,k-j1)])
  else:
   if k*2>n:
    while 0<k<j-i:
     j-=1;answer[j]=y[j];k-=int(y[j]);r+=1
   else:
    while 0<k<j-i:
     answer[i]=y[i];k-=int(y[i]);i+=1;r+=1
   answer[i:j]=int(k>0)
 assert np.array_equal(answer,y)
 return q,r
for row in csv.DictReader(open('robusto.csv')):
 key=row['series'];y=z[key][1];B=int(row['B'])
 q,r=replay(y,B)
 assert [q,r,q*64+r,max(risk(y,B,1))+64]==[int(row[f]) for f in ('counts','individual','cost','upper1')]
 print(key,len(y),int(y.sum()),q,r)
y=z['potencia8000'][1]
for count in (153,154,155):
 p,n=inspect(len(y),count,lambda i:y[i])
 print('counter test',count,n,'errors',int((p!=y).sum()))


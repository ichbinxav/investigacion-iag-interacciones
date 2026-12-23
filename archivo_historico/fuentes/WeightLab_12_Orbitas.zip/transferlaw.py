"""Intervene on O and MLP streams at previously unevaluated positions."""
from fit12 import *
import csv
L=[21,24,27]
def experiment():
 import reader11
 rows=[]
 for l in L:
  x=np.load(A/f'x{l}.npy')
  s=reader11.read_tiny(out,l);p=f'model.layers.{l}.'
  def lin(k,a):
   b=dot(a,bf(raw(k+'.weight',l)).T)
   if k+'.bias' in s:b+=s[k+'.bias']
   return b
  def measure(k,a):
   w=bf(raw(k+'.weight',l))
   m,d=w.shape
   with open(BANK/(k+'.pair'),'rb') as f:
    assert struct.unpack('<II',f.read(8))==(d,m)
    order=np.frombuffer(f.read(2*d),'<u2').reshape(-1,512)
   for j in (0,len(order)//2,len(order)-1):
    ix=order[j]
    z=np.ascontiguousarray(w.T[ix].T)
    H=e8.factor(a[:M,ix].copy(),.40 if 'down_' in k else .13)
    reserved=np.ascontiguousarray(a[held_idx+1][:,ix])
    for low,high in np.arange(1.75,5.26,.5).reshape(-1,2):
     streams=pack(z,H,low,high)
     for r,data in zip((low,high),streams):
      q=e8.recover(data,z.shape)
      err=reserved@(q-z).T
      energy=np.sum(err*err,dtype='d')
      rows.append([l,k,j,r,len(data),z.size,8*len(data)/z.size,energy])
   print('tested',l,k,len(rows),flush=True)
  a=norm(x,s[p+'input_layernorm.weight'],1e-6)
  keys=names(l)
  q,h,v=[lin(k,a) for k in keys[:3]]
  y=np.concatenate([attention(q[:M],h[:M],v[:M],cfg,M//T,T),attention(q[M:],h[M:],v[M:],cfg,4,32)])
  del a,q,h,v
  measure(keys[3],y)
  x+=lin(keys[3],y)
  a=norm(x,s[p+'post_attention_layernorm.weight'],1.e-6)
  del y,x
  measure(keys[4],a);measure(keys[5],a)
  g=lin(keys[4],a);g*=expit(g);g*=lin(keys[5],a)
  del a
  measure(keys[6],g)
  del g
 with open('transferlaw.csv','w') as f:
  wr=csv.writer(f);wr.writerow(['layer','matrix','stripe','nominal','bytes','parameters','measured','energy']);wr.writerows(rows)
if __name__=='__main__':experiment()

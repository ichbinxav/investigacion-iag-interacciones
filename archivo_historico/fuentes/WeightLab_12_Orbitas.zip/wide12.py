"""Secondary rate intervention, not an additional set of end-to-end models."""
from fit12 import *
import csv
L=[0,7,14,21,27]
F=[0,3,6]
rates_wide=np.arange(1.75,5.26,.5)
def reserve():
 d=Path('wide_raw');d.mkdir(exist_ok=True)
 for l in L:
  for k in names(l)[:3]:
   p=d/(k+'.npy')
   if not p.exists():np.save(p,raw(k+'.weight',l))
  print('source',l,flush=True)
def experiment():
 import reader11
 d=Path('wide_raw');rows=[]
 for l in L:
  x=np.load(A/f'x{l}.npy')
  s=reader11.read_tiny(out,l)[f'model.layers.{l}.input_layernorm.weight']
  a=norm(x,s,1.e-6)
  for k in names(l)[:3]:
   w=bf(np.load(d/(k+'.npy')))
   m=w.shape[0]
   with open(BANK/(k+'.pair'),'rb') as f:
    dim,height=struct.unpack('<II',f.read(8))
    assert m==height and dim==D
    order=np.frombuffer(f.read(2*D),'<u2').reshape(-1,512)
   for j in F:
    ix=order[j]
    z=np.ascontiguousarray(w.T[ix].T)
    H=e8.factor(a[:M,ix].copy(),.13)
    reserved=np.ascontiguousarray(a[held_idx][:,ix])
    for low,high in rates_wide.reshape(-1,2):
     streams=pack(z,H,low,high)
     for r,data in zip((low,high),streams):
      q=e8.recover(data,z.shape)
      err=reserved@(q-z).T
      energy=np.sum(err*err,dtype='d')
      rows.append([l,k,j,r,len(data),z.size,8*len(data)/z.size,energy])
   print('tested',l,k,len(rows),flush=True)
 with open('wide12.csv','w') as f:
  wr=csv.writer(f);wr.writerow(['layer','matrix','stripe','nominal','bytes','parameters','measured','energy']);wr.writerows(rows)
if __name__=='__main__':reserve();experiment()

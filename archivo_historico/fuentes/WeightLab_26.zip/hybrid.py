from core26 import *
def build():
 models={v:Fresh('wl%d'%v) for v in [250,275,300,325,350,400]}
 ref=models[300];fp=cache(Model(70,'fp'))
 order=np.argsort(ref.mapping);xs={};ids=np.load('cal.npy')
 def hook(k,w,x):xs[k]=x[::4].copy();return w
 Y=fp.hidden(ids,hook)[::4]
 items=[]
 for k,arr in ref.idx.items():
  if len(arr[0][1])!=2:continue
  if 'embed' in k:w=np.vstack([w for i,w in fp.stream(k)])[order]
  else:w=fp.weight(k)
  for j,(i,sh,_,_) in enumerate(arr):
   costs={};truth=w[i:i+sh[0]]
   if k in xs:features=xs[k]
   elif k=='embed_out.weight':features=Y
   else:features=None
   mass=(.5+j)**(-.95) if 'embed' in k else 1.
   for v,m in models.items():
    _,s,o,n=m.idx[k][j];m.file.seek(o)
    err=recover(m.file.read(n),s)-truth
    if features is not None:
     loss=np.mean((features@err.T)**2)/(np.mean((features@truth.T)**2)+1e-10)
    else:loss=np.mean(err**2)/np.mean(truth**2)
    costs[v]=(int(n),float(loss))
   items.append([k,j,truth.size,costs,mass])
 # Normalize scores by local 3-bit reference and weight by token frequency and layer exposure.
 for k,j,size,costs,mass in items:
  scale=size*(mass if 'embed' in k else .12)/(costs[300][1]+1e-12)
  for v,(n,c) in costs.items():costs[v]=(n,c*scale)
 # Prioritize the highest normalized benefit per extra byte, force 14% of weights at high precision.
 priority=sorted(range(len(items)),key=lambda i:(items[i][3][300][1]-items[i][3][400][1])/max(1,items[i][3][400][0]-items[i][3][300][0]),reverse=True)
 selected={};total=0
 for i in priority:
  k,j,s,c,_=items[i]
  if total<.14*fp.total:selected[(k,j)]=400;total+=s
 target=int(fp.total*3/8)-ref.bytes-5000
 def choose(lam):
  picks=selected.copy();cost=0
  for k,j,s,c,_ in items:
   v=picks.get((k,j),min([250,275,300,325,350],key=lambda t:c[t][1]+lam*c[t][0]))
   picks[(k,j)]=v;cost+=c[v][0]-c[300][0]
  return cost,picks
 lo,hi=0,10000
 for _ in range(60):
  mid=(lo+hi)/2
  if choose(mid)[0]<=target:hi=mid
  else:lo=mid
 delta,picks=choose(hi);print('protected',total/fp.total,'delta',delta,flush=True)
 doc=[];writer=Writer(70,'select')
 writer.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 for k,arr in ref.idx.items():
  for j,(i,sh,_,_) in enumerate(arr):
   t=picks.get((k,j),300);m=models[t];_,s,o,n=m.idx[k][j];m.file.seek(o)
   writer.add(k,i,sh,m.file.read(n));doc.append([k,i,sh,t,n])
 writer.finish();json.dump(doc,open('allocation.json','w'))
 assert writer.n==fp.total and os.stat(writer.name).st_size*8/fp.total<=3
if __name__=='__main__':
 build();m=cache(Fresh('select'))
 for ds in ('dev','hold'):score(m,'select',ds)

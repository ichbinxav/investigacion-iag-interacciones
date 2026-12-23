"""Recover evaluation after memory limit, selected candidate preserved before test."""
import os,json,time,re
from pcore import Pythia,np,trim
from globalfit import readcs,evaluate_many,apply
from pcore import objective
s=Pythia(1000,'mix');p=Pythia(1000,'ref');c=readcs('1b_selected.npz',s.L);size=os.path.getsize('1b_selected.npz')
z=np.load('1b_split.npz');test=z['test'];dev=z['dev'];t=time.time()
# Avoid concatenating two entire model evaluation paths.
def score(s,name,c):
 parts=[]
 if c is not None:s.m.adjust=lambda x,l:apply(x,c[l])
 elif hasattr(s.m,'adjust'):del s.m.adjust
 for a in np.array_split(test,1):
  h=s.m.hidden(a).reshape(len(a),a.shape[1]-1,s.d)
  loss,acc=objective(s,h,a)
  r=dict(ppl=float(np.exp(loss.mean())),loss=loss.mean(1).tolist(),acc=acc.mean(1).tolist());parts.append(r)
  print(name,r['ppl'],flush=True);trim()
 if hasattr(s.m,'adjust'):del s.m.adjust
 loss=sum([a['loss'] for a in parts],[]);acc=sum([a['acc'] for a in parts],[])
 return dict(ppl=float(np.exp(np.mean(loss))),loss=loss,acc=acc)
tr={}
for name,m,cs in [('base',s,None),('selected',s,c),('ref',p,None)]:
 tr[name]=score(m,name,cs);print(name,'aggregate',tr[name]['ppl'],flush=True)
cap=s.size+size;selected=set()
def cost():return s.size+sum(sum(e[3] for e in p.m.idx[k])-sum(e[3] for e in s.m.idx[k]) for k in selected)+65536
for l in [0,s.L-1,1,s.L-2,2,s.L-3]:
 for k,v in s.m.idx.items():
  if f'layers.{l}.' in k and len(v[0][1])==2:
   selected.add(k)
   if cost()>cap:selected.remove(k)
if selected:
 orig=s.m.stream
 def mixed(k):yield from (p.m.stream(k) if k in selected else orig(k))
 s.m.stream=mixed;tr['control']=score(s,'control',None);s.m.stream=orig
else:tr['control']=tr['base']
devres={}
for line in open('1b.log'):
 m=re.match(r'^(base|[A-Za-z_+]+@[0-9.]+) ([0-9.]+)$',line.strip())
 if m:devres[m[1]]={'ppl':float(m[2])}
out=dict(params=s.n,basebytes=s.size,refbytes=p.size,correctionbytes=size,selected='local_positive@0.5',dev=devres,test=tr,control_keys=sorted(selected),controlbytes=(cost() if selected else s.size),seconds_resumed=time.time()-t)
json.dump(out,open('1b_result.json','w'));print('done',time.time()-t,flush=True)

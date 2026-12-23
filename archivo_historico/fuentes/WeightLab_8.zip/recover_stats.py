import os,sys,json
from repair import Model,np,score
num,tag,ref,rmax=int(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4])
z=np.load(f'{num}_{tag}_states{rmax}.npz');ids=z['ids'];t=ids.shape[1]-1;nc=int(z['nc'])
p=f'{num}_{tag}_rep{rmax}.json';r=json.load(open(p))
r.update(base_tag=tag,ref_tag=ref)
for name,mode,arr in [('base',tag,'hb'),('ref',ref,'hp')]:
 if isinstance(r[name],dict):continue
 m=Model(num,mode);h=z[arr];x=h if name=='base' else h[nc:]
 loss,acc=score(m,x,ids[nc//t:])
 r[name]=dict(loss=loss.mean(1).tolist(),acc=acc.mean(1).tolist())
 print(name,np.exp(loss[r['dev']:].mean()),flush=True)
json.dump(r,open(p,'w'))
q=f'{num}_{tag}_final{rmax}.json'
if os.path.exists(q):
 o=json.load(open(q));o.update(r);json.dump(o,open(q,'w'))

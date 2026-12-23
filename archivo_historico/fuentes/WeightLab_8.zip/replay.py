"""Reproduce stored low-rank and head correction on the first two test windows."""
import json,sys
from repair import Model,np,emb,block,score
num,tag,rmax=int(sys.argv[1]),sys.argv[2],int(sys.argv[3])
r=json.load(open(f'{num}_{tag}_final{rmax}.json'))
z=np.load(f'{num}_{tag}_samples{rmax}.npz');ids=z['ids'][r['cal']+r['dev']:][:2]
layer=np.load(f'{num}_{tag}_layer{rmax}.npz')
head=np.load(f'{num}_{tag}_head{rmax}.npz')
s=Model(num,tag);x=emb(s,ids)
for l in range(s.layers):
 x=block(s,x,l)
 if f'{l}_0' in layer:
  u,v,b=(layer[f'{l}_{j}'].astype('f') for j in range(3));x=x+x@u@v+b
x=s.norm(x,'gpt_neox.final_layer_norm').reshape(-1,s.dim)
f=x@head['U'].astype('f');co=head['coeff'];sc=head['scale'].astype('f');b=head['bias'].astype('f')
alpha=float(head['alpha'])
def extra(i,w):return np.float32(alpha)*(f@(co[i:i+len(w)].astype('f')*sc[i:i+len(w),None]).T+b[i:i+len(w)])
loss,acc=score(s,x,ids,extra)
target=np.array(r['head']['loss'][r['dev']:r['dev']+2])
delta=np.max(abs(loss.mean(1)-target))
print(num,'max loss difference',delta,'actual',loss.mean(1).tolist(),'expected',target.tolist(),flush=True)
assert delta<1e-4

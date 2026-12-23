"""Recover the finite-direction Fisher experiment after memory failure.
Printed coefficients were retained to eight decimals. Full covariance matrix was lost; repeat fisher_exact.py to regenerate.
"""
import json,os,time,ast,re
from pcore import Pythia,np,objective,trim
from globalfit import castc,scaled,serial,readcs,apply
s=Pythia(1000,'mix');z=np.load('1b_split.npz');dev=z['dev'];test=z['test'];prior=np.load('1000_mix_layer128.npz')
cs=[castc(prior[f'{l}_0'][:,:12],prior[f'{l}_1'][:12]) if f'{l}_0' in prior else None for l in range(s.L)]
g=[(l,7-l,8+l,15-l) for l in range(4)]
line=next(x for x in open('fisher.log') if x.startswith('KL '))
match=re.search(r'full \[(.*?)\] (\{.*?\}) diag \[(.*?)\] (\{.*?\})',line)
assert match
b=np.fromstring(match[1],sep=' ');d=np.fromstring(match[3],sep=' ');bm=ast.literal_eval(match[2]);dm=ast.literal_eval(match[4])
def coeff(beta,a):
 return [scaled([u],float(beta[next(i for i,v in enumerate(g) if l in v)])*a)[0] if u else None for l,u in enumerate(cs)]
def score(ids,c):
 if c is not None:s.m.adjust=lambda x,l:apply(x,c[l])
 else:
  if hasattr(s.m,'adjust'):del s.m.adjust
 h=s.m.hidden(ids).reshape(len(ids),ids.shape[1]-1,s.d);loss,acc=objective(s,h,ids)
 trim()
 return dict(ppl=float(np.exp(loss.mean())),loss=loss.mean(1).tolist(),acc=acc.mean(1).tolist())
dr={}
for l in open('fisher.log'):
 m=re.match(r'^(base|positive|full@0.5) ([0-9.]+)$',l.strip())
 if m:dr[m[1]]=dict(ppl=float(m[2]))
cs_opts={'base':None,'positive':cs,'full@0.5':coeff(b,.5),'full@1':coeff(b,1.),'diag@0.5':coeff(d,.5),'diag@1':coeff(d,1.)}
for k in ['full@1','diag@0.5','diag@1']:
 dr[k]=score(dev,cs_opts[k]);print(k,dr[k]['ppl'],flush=True)
best=min(dr,key=lambda k:dr[k]['ppl']);c=cs_opts[best]
if c is None:
 size=0;tr=json.load(open('1b_result.json'))['test']['base']
else:
 size=serial(c,path='fisher_selected.npz');assert size+s.size<=s.n*5//16
 c=readcs('fisher_selected.npz',s.L);p=[score(a,c) for a in np.array_split(test,2)]
 loss=sum([a['loss'] for a in p],[]);acc=sum([a['acc'] for a in p],[])
 tr=dict(ppl=float(np.exp(np.mean(loss))),loss=loss,acc=acc)
out=dict(params=s.n,basebytes=s.size,correctionbytes=size,selected=best,full=b.tolist(),diag=d.tolist(),groups=g,full_surrogate=bm,diag_surrogate=dm,dev=dr,test={'fisher_selected':tr},note='Full Fisher was evaluated and kept in log; OOM after initial dev batch. Coefficients recovered at logged precision, and full covariance array not retained.')
json.dump(out,open('fisher_result.json','w'));print('done',best,tr['ppl'],flush=True)

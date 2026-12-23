"""Five allocations. Requires only calibration sketches and lengths. No test logits."""
import numpy as np,json,hashlib,time,math,sys
from scipy.optimize import milp,Bounds,LinearConstraint
from pathlib import Path
CODES=['F','C','S','P','G']
def features():
 data=np.load('features12.npz');j=json.load(open('bytes12.json'))
 stats=data['stats'];n=data['n'];keys=data['key'];li=data['layer']
 assert sum(n)==6525288448 and j['parameters']==7615616512 and len(j['body'])==196
 length=stats[:,:,0].astype('i8')
 header=sum(v[0] for v in j['common'].values())+sum(t['fixed'] for t in j['body'].values())
 floor=header+length[:,0].sum();budget=j['max_bytes']-floor
 cost=length[:,1]-length[:,0]
 assert cost.min()>=0 and 0<budget<cost.sum()
 for k,r in j['body'].items():assert np.array_equal(length[keys==k],r['sizes'])
 # Independent of the signed Fisher projection. The scale adjusts for
 # the estimated mean signal energy of a stripe in the same projection.
 a=data['prior']**2
 col=np.empty(len(a))
 for k in j['body']:col[keys==k]=a[keys==k].mean()
 signed=data['vector'].astype('d')
 assert signed.shape==(len(n),2,64)
 dF=data['fisher'][:,:,::2].sum(2)
 dS=stats[:,:,2]/col[:,None]
 dP=(stats[:,:,2]+4.*stats[:,:,4])/col[:,None]
 # Normalize to typical energy per weight and shrink extremes of sensitivity.
 def rescale(d):
  u=(d[:,0]/n)
  return d/max(np.median(u[u>0]),1e-36)
 f,s,p=map(rescale,[dF,dS,dP])
 # Smooth multiplicative prior, fixed before the first scoring run.
 role=np.array([{'v_proj':2.65,'k_proj':2.25,'o_proj':1.7,'q_proj':1.5,'down_proj':1.18,'gate_proj':1,'up_proj':1}[k.split('.')[-1]] for k in keys])
 depth=np.where(li<4,1.9,np.where(li>=24,1.55,1.0))
 base=role*depth
 # Combine a measured low-rate energy and the predicted one-step gain, in
 # order to damp oscillations when the response happens to be large.
 def stabilize(x,w):
  amp=x[:,0]/n
  signal=amp.clip(.025,40)**w*base**(1-w)
  factor=x[:,1]/x[:,0].clip(1.e-32)
  scale=2.**(-16.*cost/n)
  frac=.82*factor.clip(.02,1.6)+.18*scale
  return (n*signal)[:,None]*np.column_stack([np.ones(len(n)),frac])
 FS=stabilize(f,.75)
 SS=stabilize(s,.78)
 PS=stabilize(p,.8)
 joint=(.50*FS+.19*SS+.20*PS+.11*stabilize(s,0))
 # Empirical signed first-order response at the SAME positions across layers.
 # Normalize the signed coordinates jointly to keep an extreme token
 # from controlling every layer. Other half for out-of-coordinate checks.
 def project(u):
  r=np.sqrt((u[:,0,:]**2).sum(axis=0)).clip(1e-24)
  return u/r.clip(min=np.median(r)*.33)*np.sqrt(joint[:,0].sum()/u.shape[-1])
 z=project(signed[:,:,::2]);v=project(signed[:,:,1::2])
 return (data,j,int(floor),int(budget),cost,{'F':FS,'S':SS,'P':PS,'G':joint},z,v)
def greedy(score,c,b):
 gain=score[:,0]-score[:,1]
 price=np.divide(gain,c,out=np.where(gain>0,np.inf,-np.inf),where=c!=0)
 order=np.argsort(-price,kind='stable')
 a=np.zeros(len(c),dtype=bool)
 for i in order:
  if gain[i]>0 and c[i]<=b:a[i]=True;b-=c[i]
 return a
def certify(score,c,b,x):
 # LP relaxation of separable binary upgrades. Bound a posteriori.
 gain=score[:,0]-score[:,1]
 p=gain[c>0]/c[c>0]
 v=c[c>0];order=np.argsort(-p)
 i=np.searchsorted(np.cumsum(v[order]),b,side='right')
 lam=max(0.,p[order[i]]) if i<len(order) else 0.
 lower=float((np.minimum(score[:,0],score[:,1]+c*lam)).sum()-lam*b)
 used=int(c@x.astype('i8'));actual=float(np.where(x,score[:,1],score[:,0]).sum())
 assert used<=b and lower<=actual*(1+1e-12)
 return dict(lambda_bytes=float(lam),lower=lower,value=actual,max_gap_pct=float((actual-lower)*100/lower))
def global_allocate(score,c,b):
 gain=score[:,0]-score[:,1]
 start=greedy(score,c,b)
 # A feasible greedy solution and its relaxation certify the gap even if
 # the integer solver stops at a time limit.
 res=milp(-gain/1e6,integrality=np.ones(len(c)),bounds=Bounds(0,1),constraints=LinearConstraint(c[None,:],0,b),options=dict(time_limit=12.,mip_rel_gap=1e-7,node_limit=5000,presolve=True))
 if res.x is None:return start
 a=res.x>.5
 return a if c[a].sum()<=b and gain[a].sum()>=gain[start].sum() else start
def cancel(score,c,b,z,start):
 # Coordinate exchanges, including the actual signed response from the high
 # stream, not just its predicted length contraction.
 h=start.copy()
 gain=score[:,0]-score[:,1]
 delta=z[:,1]-z[:,0]
 baseline=z[:,0].sum(0)
 def vector(a):return baseline+delta[a].sum(0)
 def obj(a):
  t=vector(a)
  return float(-gain[a].sum()+.075*(t@t))
 trace=[obj(h)]
 for _ in range(120):
  t=vector(h);plus=np.flatnonzero(~h);minus=np.flatnonzero(h)
  a=delta[plus];d=delta[minus]
  gap=b-c[h].sum()
  cost_in=-gain[plus]+.075*(2*a@t+np.einsum('ij,ij->i',a,a))
  cost_out=gain[minus]+.075*(-2*d@t+np.einsum('ij,ij->i',d,d))
  # Exchange pair or upgrade a single stripe. Do not remove isolated
  # upgrades, so all candidates remain near the same physical capacity.
  change=cost_in[:,None]+cost_out[None,:]-.15*(a@d.T)
  change[c[plus,None]>gap+c[minus][None,:]]=np.inf
  x,y=np.unravel_index(change.argmin(),change.shape)
  cost_in[c[plus]>gap]=np.inf
  m=cost_in.argmin()
  if min(cost_in[m],change[x,y])>=-1.e-6:break
  if cost_in[m]<=change[x,y]:h[plus[m]]=True
  else:h[plus[x]]=True;h[minus[y]]=False
  assert c[h].sum()<=b
  trace.append(obj(h));assert trace[-1]<trace[-2]
 return h,trace
def solve():
 data,j,floor,b,c,scores,z,v=features()
 res={k:greedy(scores[k],c,b) for k in ('F','P','S')}
 res['G']=global_allocate(scores['G'],c,b)
 res['C'],trace=cancel(scores['G'],c,b,z,res['G'])
 out={'min_size':floor,'extra_budget':b,'trace':trace,'models':{},'units':len(c)}
 for code in CODES:
  a=res[code];used=int(c[a].sum());idx=a.astype('i')
  assert used<=b
  cert=certify(scores['G' if code=='C' else code],c,b,a)
  pred={k:float(q[np.arange(len(c)),idx].sum()) for k,q in scores.items()}
  for k,o in [('cross_train',z),('cross_hold',v)]:
   signed=o[np.arange(len(c)),idx].sum(0)
   pred[k]=float(signed@signed)
  pred['C']=pred['G']+.075*pred['cross_train']
  rec=dict(bytes=floor+used,free=b-used,bpw=8*(floor+used)/j['parameters'],upgraded=int(a.sum()),mask=''.join(str(i) for i in idx),objective=pred,certificate_separable=cert)
  out['models'][code]=rec
  print(code,rec['bytes'],rec['bpw'],rec['free'],rec['upgraded'],pred,cert,flush=True)
 assert len(set(m['mask'] for m in out['models'].values()))==len(CODES)
 json.dump(out,open('plans12.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':solve()

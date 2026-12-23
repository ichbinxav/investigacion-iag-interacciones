"""One more exact joint loss gradient step, same rank and bytes; no expansion of stored model."""
import os,json,time,numpy as np
from qcore import Qwen
from globalfit import readcs,back,castc,evaluate_many,serial
def main():
 t=time.time();s=Qwen();r=json.load(open('q_trust_result.json'))
 if r['selected']=='base':
  print('No nonzero trust step selected',flush=True);return
 c=readcs('q_trust.npz',s.L);a=np.load('cal7.npy');cal=a[:4,:65];dev=a[4:,:65]
 delta={}
 for l,x,g in back(s,cal,cor=c):
  U,V,b,h=c[l];rms=np.sqrt((x*x).mean((0,1))).clip(.02)
  def norm(z):
   v=np.sqrt(np.mean(z*z,axis=0));return np.mean(z,axis=0)/(v+.5*np.median(v)+1e-10)
  db=-.04*rms*norm((g*rms).mean(1));dg=-.015*norm((g*x).mean(1))
  dv=-norm(((x@U.astype('f'))*(g@V.astype('f').T)).mean(1)) if U is not None else None
  delta[l]=(db,dg,dv);print('refine adjoint',l,flush=True)
 def opts(alpha):
  ans=[]
  for l,cc in enumerate(c):
   U,V,b,h=cc;db,dg,dv=delta[l]
   v=V.astype('f')*(1+5*alpha*dv[:,None]) if V is not None else None
   ans.append(castc(U,v,b.astype('f')+alpha*db,h.astype('f')+alpha*dg))
  return ans
 candidates=[('initial',c,1.),('step0.01',opts(.01),1.),('step0.02',opts(.02),1.)]
 dr=evaluate_many(s,dev,candidates,3);best=min(dr,key=lambda k:dr[k]['ppl']);print('refine choose',best,flush=True)
 if best=='initial':
  out=dict(selected='initial',dev=dr,test=r['test'],correctionbytes=r['correctionbytes'],basebytes=s.size,params=s.n,note='No new test required; previous candidate retained.')
 else:
  d=next(x for k,x,_ in candidates if k==best);size=serial(d,path='q_refine.npz');assert size+s.size<=s.n*5//16
  d=readcs('q_refine.npz',s.L);test=np.load('test7.npy')[::3]
  p=[evaluate_many(s,a,[('refine_selected',d,1.)],1)['refine_selected'] for a in np.array_split(test,2)]
  loss=sum([a['loss'] for a in p],[]);acc=sum([a['acc'] for a in p],[])
  out=dict(selected=best,dev=dr,test={'refine_selected':dict(ppl=float(np.exp(np.mean(loss))),loss=loss,acc=acc)},correctionbytes=size,basebytes=s.size,params=s.n)
 out['seconds']=time.time()-t;json.dump(out,open('q_refine_result.json','w'));print('done',time.time()-t,flush=True)
if __name__=='__main__':main()

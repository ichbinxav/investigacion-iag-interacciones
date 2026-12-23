"""Fit an output residual in a shared activation subspace; store int8 coefficients and half precision scales."""
import os,sys,time,json
import numpy as np
from scipy.linalg import eigh,cho_factor,cho_solve
from scipy.special import logsumexp
from repair import Model,score,clear
def main(num,tag,ref,rmax,headrank):
 f=f'{num}_{tag}_states{rmax}.npz';z=np.load(f);hs=z['hs'];hp=z['hp'];hb=z['hb'];ids=z['ids'];nc=int(z['nc']);nd=int(z['nd']);T=ids.shape[1]-1
 s,p=Model(num,tag),Model(num,ref)
 r=json.load(open(f'{num}_{tag}_rep{rmax}.json'))
 cap=int(2.75*s.total/8)-s.bytes-r['layerbytes'];V=50304
 # include both per-row scale and bias, and a conservative metadata bound
 headrank=min(headrank,(cap-V*4-10000)//(V+2*s.dim))
 if headrank<=0:raise ValueError('head budget')
 print('head budget',cap,'rank',headrank,flush=True)
 x=hs[:nc];mu=x.mean(0);sd=x.std(0).clip(.01)
 A=(x-mu)/sd
 ev,U=eigh(A.T@A,subset_by_index=[s.dim-headrank,s.dim-1],check_finite=False)
 U=(U[:,::-1]/sd[:,None]).astype('f2')
 F=hs@U.astype('f');fc=F[:nc];fmu=fc.mean(0)
 cov=(fc-fmu).T@(fc-fmu);cov.flat[::len(cov)+1]+=.10*np.mean(np.diag(cov))
 inv=cho_factor(cov,lower=True,check_finite=False)
 # teacher rows in original vocab order; f16 is only for calibration regression target
 R=np.empty((V,s.dim),'f2')
 for i,w in p.stream('embed_out.weight'):R[i:i+len(w)]=w.astype('f2')
 order=np.argsort(s.mapping) if hasattr(s,'mapping') else np.arange(V)
 coeff=np.empty((V,headrank),np.int8);scale=np.empty(V,'f2');bias=np.empty(V,'f2')
 # use chunks & train on calibration only
 for i,w in s.stream('embed_out.weight'):
  j=i+len(w);target=hp[:nc]@R[order[i:j]].astype('f').T-x@w.T
  ymu=target.mean(0)
  v=cho_solve(inv,(fc-fmu).T@(target-ymu),check_finite=False).T
  vs=(np.max(abs(v),axis=1)/127).clip(1e-6).astype('f2')
  q=np.clip(np.round(v/vs[:,None]),-127,127).astype(np.int8)
  coeff[i:j]=q;scale[i:j]=vs
  bias[i:j]=(ymu-(q.astype('f')*vs[:,None])@fmu).astype('f2')
 del R;clear()
 # Rank fixed for this run, select alpha on dev; avoid looking at test while picking.
 dev=ids[nc//T:(nc+nd)//T];test=ids[(nc+nd)//T:]
 alphas=[0.,.25,.5,.75,1.]
 def evaluate(alphas,a,b,part):
  hidden=hs[a:b];feat=F[a:b];py=part[:,1:].ravel();py=s.mapping[py] if hasattr(s,'mapping') else py
  den=np.full((len(alphas),len(py)),-np.inf);truth=np.zeros_like(den);top=den.copy();pred=np.zeros_like(den,int)
  for i,w in s.stream('embed_out.weight'):
   j=i+len(w);base=hidden@w.T;d=feat@(coeff[i:j].astype('f')*scale[i:j,None]).T+bias[i:j].astype('f')
   for k,alpha in enumerate(alphas):
    L=base+np.float32(alpha)*d
    den[k]=np.logaddexp(den[k],logsumexp(L,1))
    sel=(py>=i)&(py<j);truth[k,sel]=L[sel,py[sel]-i]
    mx=L.max(1);pred[k]=np.where(mx>top[k],L.argmax(1)+i,pred[k]);top[k]=np.maximum(top[k],mx)
  return (den-truth).reshape(len(alphas),len(part),-1).mean(2),(pred==py).reshape(len(alphas),len(part),-1).mean(2)
 dl,da=evaluate(alphas,nc,nc+nd,dev);i=int(dl.mean(1).argmin());alpha=alphas[i]
 print('dev',[(a,float(np.exp(l.mean()))) for a,l in zip(alphas,dl)],'selected',alpha,flush=True)
 tl,ta=evaluate([alpha],nc+nd,len(hs),test)
 out=f'{num}_{tag}_head{rmax}.npz'
 np.savez(out,U=U,coeff=coeff,scale=scale,bias=bias,alpha=np.float32(alpha))
 if alpha==0:
  # skip unused head in effective rate; file remains an experiment
  cost=0
 else:cost=os.path.getsize(out)
 total=s.bytes+r['layerbytes']+cost
 r['head']=dict(loss=np.r_[dl[i],tl[0]].tolist(),acc=np.r_[da[i],ta[0]].tolist(),alpha=alpha,rank=headrank,bytes=cost,rate=8*total/s.total,dev_curve=[float(np.exp(l.mean())) for l in dl])
 json.dump(r,open(f'{num}_{tag}_final{rmax}.json','w'))
 print('test base/ref/layer/head',*[round(float(np.exp(np.mean(r[k]['loss'][r['dev']:]))),5) for k in ['base','ref','layer','head']],'rate',8*total/s.total,flush=True)
if __name__=='__main__':main(int(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]))

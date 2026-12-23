"""Student-vocabulary marginal calibration. Choose bias strength and temperature on dev only."""
import os,sys,json
from repair import Model,np,logsumexp
num,tag,ref,rmax=int(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4])
r=json.load(open(f'{num}_{tag}_final{rmax}.json'))
z=np.load(f'{num}_{tag}_states{rmax}.npz');h=z['hs'];hp=z['hp'];ids=z['ids'];nc,nd=int(z['nc']),int(z['nd']);T=ids.shape[1]-1
s,p=Model(num,tag),Model(num,ref)
Q=np.load(f'{num}_{tag}_head{rmax}.npz')
U,co,sc,bias,alpha=Q['U'].astype('f'),Q['coeff'],Q['scale'].astype('f'),Q['bias'].astype('f'),float(Q['alpha'])
F=h@U;V=50304
def student(a,b,i,w):
 j=i+len(w);return h[a:b]@w.T+np.float32(alpha)*(F[a:b]@(co[i:j].astype('f')*sc[i:j,None]).T+bias[i:j])
# Compute exact log-normalizers on calibration then marginals.
dt=np.full(nc,-np.inf);ds=dt.copy()
for i,w in p.stream('embed_out.weight'):dt=np.logaddexp(dt,logsumexp(hp[:nc]@w.T,1))
for i,w in s.stream('embed_out.weight'):ds=np.logaddexp(ds,logsumexp(student(0,nc,i,w),1))
pt=np.zeros(V);qs=np.zeros(V)
for i,w in p.stream('embed_out.weight'):
 pt[i:i+len(w)]=np.exp(hp[:nc]@w.T-dt[:,None]).sum(0)
if hasattr(s,'mapping'):pt=pt[np.argsort(s.mapping)]
for i,w in s.stream('embed_out.weight'):qs[i:i+len(w)]=np.exp(student(0,nc,i,w)-ds[:,None]).sum(0)
b=np.log((pt+.02)/(qs+.02)).clip(-2.,2.).astype('f2')
# Predeclared small grid includes zero and identity.
grid=[(a,t) for a in (0.,.25,.5,.75,1.) for t in (.95,1.,1.05)]
def evaluate(a,bidx,grid):
 part=ids[a//T:bidx//T];y=part[:,1:].ravel()
 if hasattr(s,'mapping'):y=s.mapping[y]
 den=np.full((len(grid),len(y)),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=np.zeros_like(mx,int)
 for i,w in s.stream('embed_out.weight'):
  j=i+len(w);L=student(a,bidx,i,w)
  sel=(y>=i)&(y<j)
  for k,(g,t) in enumerate(grid):
   l=np.float32(t)*L+np.float32(g)*b[i:j].astype('f')
   den[k]=np.logaddexp(den[k],logsumexp(l,axis=1));truth[k,sel]=l[sel,y[sel]-i]
   lm=l.max(1);pred[k]=np.where(lm>mx[k],l.argmax(1)+i,pred[k]);mx[k]=np.maximum(mx[k],lm)
 return (den-truth).reshape(len(grid),len(part),-1).mean(2),(pred==y).reshape(len(grid),len(part),-1).mean(2)
dl,da=evaluate(nc,nc+nd,grid);i=int(dl.mean(1).argmin());chosen=grid[i];tl,ta=evaluate(nc+nd,len(h),[chosen])
out=f'{num}_{tag}_marginal{rmax}.npz';np.savez(out,bias=b,strength=np.float32(chosen[0]),temperature=np.float32(chosen[1]))
cost=os.path.getsize(out);r['marginal']=dict(loss=np.r_[dl[i],tl[0]].tolist(),acc=np.r_[da[i],ta[0]].tolist(),chosen=chosen,bytes=cost,rate=r['head']['rate']+8*cost/r['params'],dev_grid=[[g,t,float(np.exp(l.mean()))] for (g,t),l in zip(grid,dl)])
json.dump(r,open(f'{num}_{tag}_marginal{rmax}.json','w'))
print('chosen',chosen,'test',np.exp(tl.mean()),'rate',r['marginal']['rate'],flush=True)

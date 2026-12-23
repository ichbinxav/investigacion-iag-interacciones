"""Finite-menu bounds with a joint squared norm. Depends only on calibration."""
from choose12 import *
from scipy.stats import spearmanr
def dual(score,z,c,b,v,alpha=.075):
 q=score+2*alpha*(z@v)
 ok=c>0
 gains=q[ok,0]-q[ok,1]
 val=gains/c[ok]
 order=np.argsort(-val)
 j=np.searchsorted(np.cumsum(c[ok][order]),b,side='right')
 price=max(0.,val[order[j]]) if j<len(order) else 0.
 lower=float(np.minimum(q[:,0],q[:,1]+c*price).sum()-price*b-alpha*(v@v))
 return lower,float(price)
def run():
 d,meta,floor,budget,c,ss,t,v=features()
 plan=json.load(open('plans12.json'))
 G=ss['G']
 nm={k:np.array(list(map(int,w['mask']))) for k,w in plan['models'].items()}
 h=nm['C']
 idx=np.arange(len(c))
 z=t[idx,h].sum(0)
 J=G[idx,h].sum()+.075*(z@z)
 assert np.isclose(J,plan['models']['C']['objective']['C'])
 tests=[]
 # Each of the tangent planes gives an unconditional lower bound on
 # this particular finite proxy, independently of how the plane is chosen.
 for f in [0.,.01,.02,.05,.1,.2,.3,.4,.5,.75,1.]:
  lower,price=dual(G,t,c,budget,z*f)
  assert lower<=J*(1+1e-12)
  tests.append({'scale':f,'lower':lower,'lambda':price})
 top=max(tests,key=lambda x:x['lower'])
 out=dict(calibration_J=J,best=top,max_gap_pct=float(100*(J/top['lower']-1)),trials=tests)
 assert np.isclose(tests[0]['lower'],plan['models']['G']['certificate_separable']['lower'])
 r=8*c/d['n'];s=d['stats']
 ok=(r>.05)&np.all(s[:,:,2:4]>0,axis=(1,2))
 col=np.empty(len(c))
 for k in meta['body']:
  m=d['key']==k;col[m]=np.mean(d['prior'][m]**2)
 realized=(s[:,0,3]-s[:,1,3])/col
 a=t[:,0];delta=a-t[:,1]
 gc=G[:,0]-G[:,1]+.075*(2*delta@a.sum(0)-(delta*delta).sum(1))
 out['C_at_lowest_vs_reserved_energy']=float(spearmanr(gc[ok]/c[ok],realized[ok]/c[ok]).statistic)
 out['differences']={k:{q:int((x!=y).sum()) for q,y in nm.items()} for k,x in nm.items()}
 out['groups']={}
 for role in sorted({k.split('.')[-1] for k in d['key']}):
  m=ok&np.array([k.split('.')[-1]==role for k in d['key']])
  ratio=s[m,1,3]/s[m,0,3];est=2**(-2*r[m])
  out['groups'][role]=dict(n=int(m.sum()),exponent=float(np.median(-np.log2(ratio)/r[m])),ratio=float(np.median(ratio)),prediction=float(np.median(est)),error=float(np.median(abs(est/ratio-1.))))
 json.dump(out,open('bound12.json','w'),allow_nan=False,indent=2)
 print('C',out['max_gap_pct'],'%',out['differences']['G'])
if __name__=='__main__':run()
